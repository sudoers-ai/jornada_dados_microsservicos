# -*- coding: utf-8 -*-
"""A prova de cada etapa.

    make conferir e=3        uma etapa
    make conferir            todas

A conferencia olha o ESTADO do ambiente (o banco, os servicos), nao o que
voce digitou, e tambem a resposta que voce gravou em respostas/eN.txt. Como
os dados sao fixos, o repositorio sabe o numero que cada etapa tem que dar.
"""
import sys

import httpx

from liga.acoes import EVENTO_E5, LOTES
from liga.etapas import ETAPAS, conta, nome, pasta
from liga.nucleo import A, C, F, N, PEDIDO, R, V, ler_resposta
from servicos.comum import bd

ESPERADO = {1: 390, 2: 0, 3: 3, 4: 401, 5: 1, 6: 2, 7: 3, 8: 5}
PERGUNTA = {
    1: "a soma cobrada dos 3 pedidos (em reais, numero inteiro)",
    2: "quantas reservas ficaram penduradas",
    3: "quantos pedidos foram aceitos com o pagamento fora",
    4: "o codigo HTTP com que o parceiro recusou o aviso forjado",
    5: "quantas cobrancas o pedido e5-01 recebeu",
    6: "a versao do evento do pedido com cupom, na plataforma",
    7: "quantas falhas seguidas abrem o disjuntor",
    8: "quantos pedidos do lote e8 chegaram a plataforma",
}


class Rel:
    def __init__(self):
        self.linhas, self.pend = [], []

    def ok(self, t):
        self.linhas.append("  %s✅%s %s" % (V, F, t))

    def erro(self, t, *det):
        self.pend.append(t)
        self.linhas.append("  %s❌%s %s" % (R, F, t))
        for d in det:
            self.linhas.append("       %s" % d)


def _ids(e):
    return [l[0] for l in LOTES[e]]


def _c1(rel):
    conc = bd.um("SELECT count(*) FROM pedido.pedido WHERE pedido_id = ANY(%s) AND status='concluido'", (_ids(1),))
    if conc != 3:
        return rel.erro("os 3 pedidos síncronos ainda não foram concluídos (%s de 3)" % (conc or 0),
                        "rode o fluxo: make passo e=1")
    rel.ok("os 3 pedidos passaram por estoque e pagamento e foram concluidos")
    res = bd.um("SELECT count(*) FROM estoque.reserva WHERE pedido_id = ANY(%s) AND status='reservado'", (_ids(1),))
    cob = bd.um("SELECT count(*) FROM pagamento.cobranca WHERE pedido_id = ANY(%s)", (_ids(1),))
    rel.ok("cada servico e dono do SEU dado: %d reservas (estoque) e %d cobrancas (pagamento)" % (res, cob)) \
        if res == 3 and cob == 3 else rel.erro("faltam reservas (%d) ou cobrancas (%d): esperado 3 e 3" % (res, cob))
    try:
        caminhos = httpx.get(PEDIDO + "/openapi.json", timeout=10).json().get("paths", {})
        rel.ok("o contrato OpenAPI do pedido expoe POST /pedidos") if "/pedidos" in caminhos \
            else rel.erro("o OpenAPI do pedido nao expoe /pedidos")
    except httpx.HTTPError:
        rel.erro("o servico de pedido nao respondeu em /openapi.json", "make status")


def _c2(rel):
    fal = bd.um("SELECT count(*) FROM pedido.pedido WHERE pedido_id = ANY(%s) AND status='falhou'", (_ids(2),))
    if fal != 2:
        return rel.erro("os 2 pedidos da cascata ainda não falharam (%s de 2)" % (fal or 0), "make passo e=2")
    rel.ok("com o pagamento fora, os 2 pedidos sincronos falharam junto")
    penduradas = bd.um("SELECT count(*) FROM estoque.reserva WHERE pedido_id = ANY(%s) AND status='reservado'", (_ids(2),))
    rel.ok("nenhuma reserva ficou pendurada: a falha foi compensada") if penduradas == 0 \
        else rel.erro("%d reserva(s) ficaram penduradas: a compra falhou pela metade" % penduradas)


def _c3(rel):
    conc = bd.um("SELECT count(*) FROM pedido.pedido WHERE pedido_id = ANY(%s) AND status='concluido'", (_ids(3),))
    rec = bd.um("SELECT count(*) FROM pedido.pedido WHERE pedido_id = ANY(%s)", (_ids(3),))
    if rec != 3:
        return rel.erro("os 3 pedidos assíncronos ainda não foram recebidos (%s de 3)" % (rec or 0), "make passo e=3")
    rel.ok("os 3 pedidos foram ACEITOS mesmo com o pagamento fora (202)")
    rel.ok("e foram concluidos depois, quando o pagamento voltou") if conc == 3 \
        else rel.erro("so %d dos 3 pedidos chegaram a 'concluido'" % (conc or 0), "o pagamento voltou? espere e confira de novo")


def _c4(rel):
    pid = _ids(4)[0]
    not_ = bd.um("SELECT count(*) FROM parceiro.notificacao WHERE pedido_id = %s", (pid,))
    rec = bd.um("SELECT count(*) FROM parceiro.recusada")
    if not not_:
        return rel.erro("o parceiro ainda não recebeu o aviso assinado do pedido %s" % pid, "make passo e=4")
    rel.ok("o parceiro recebeu o aviso assinado do pedido %s" % pid)
    rel.ok("e recusou o aviso forjado (sem a assinatura certa)") if rec else \
        rel.erro("nenhum aviso forjado foi recusado: o parceiro deveria recusar com 401")


def _c5(rel):
    cob = bd.um("SELECT count(*) FROM pagamento.cobranca WHERE pedido_id = 'e5-01'")
    visto = bd.um("SELECT count(*) FROM pagamento.processados WHERE evento_id = %s", (EVENTO_E5,))
    if not visto:
        return rel.erro("o evento de pagamento ainda não foi processado", "make passo e=5")
    rel.ok("o mesmo evento chegou 3 vezes e ficou registrado uma vez (idempotencia)")
    rel.ok("o pedido e5-01 foi cobrado exatamente 1 vez") if cob == 1 \
        else rel.erro("o pedido e5-01 tem %s cobranca(s): o esperado e 1" % cob)


def _c6(rel):
    linha = bd.consulta("SELECT versao, cupom FROM plataforma.pedidos WHERE pedido_id = 'e6-01'")
    v1 = bd.consulta("SELECT versao, cupom FROM plataforma.pedidos WHERE pedido_id = 'e6-02'")
    esq = bd.um("SELECT count(*) FROM plataforma.esquemas WHERE nome='pedido-evento' AND compativel")
    if not linha:
        return rel.erro("o pedido com cupom ainda não chegou à plataforma", "make passo e=6")
    rel.ok("a plataforma leu o evento v2 (com cupom '%s')" % linha[0]["cupom"]) if linha[0]["versao"] == 2 and linha[0]["cupom"] \
        else rel.erro("o pedido e6-01 deveria estar na versao 2, com cupom")
    rel.ok("e leu tambem o evento v1 (sem cupom), sem quebrar") if v1 and v1[0]["versao"] == 1 and v1[0]["cupom"] is None \
        else rel.erro("o pedido e6-02 (v1, sem cupom) nao chegou certo")
    rel.ok("o registro de esquemas tem as 2 versoes, compativeis") if esq == 2 \
        else rel.erro("o registro de esquemas deveria ter as versoes 1 e 2 compativeis")


def _c7(rel):
    c = bd.consulta("SELECT estado, ja_abriu FROM pedido.circuito WHERE servico='estoque'")
    if not c or not c[0]["ja_abriu"]:
        return rel.erro("o disjuntor do estoque ainda não abriu", "make passo e=7")
    rel.ok("o disjuntor do estoque abriu depois das falhas seguidas")
    vivo = False
    try:
        vivo = httpx.get(PEDIDO + "/health", timeout=10).status_code == 200
    except httpx.HTTPError:
        pass
    rel.ok("e o servico de pedido continuou de pe: a falha de um nao derrubou os outros") if vivo \
        else rel.erro("o servico de pedido nao respondeu")


def _c8(rel):
    ids = _ids(8)
    conc = bd.um("SELECT count(*) FROM pedido.pedido WHERE pedido_id = ANY(%s) AND status='concluido'", (ids,))
    na = bd.um("SELECT count(*) FROM plataforma.pedidos WHERE pedido_id = ANY(%s)", (ids,))
    pend = bd.um("SELECT count(*) FROM pedido.outbox WHERE enviado_em IS NULL AND chave = ANY(%s)", (ids,))
    if conc != 5:
        return rel.erro("os 5 pedidos do lote e8 ainda não foram concluídos (%s de 5)" % (conc or 0), "make passo e=8")
    rel.ok("os 5 pedidos foram concluidos")
    rel.ok("todos os 5 chegaram a plataforma: nenhum pedido ficou sem evento") if na == 5 \
        else rel.erro("so %s dos 5 pedidos chegaram a plataforma" % (na or 0))
    rel.ok("a outbox foi drenada: nada preso") if pend == 0 \
        else rel.erro("%s evento(s) presos na outbox" % pend)


_CHECKS = {1: _c1, 2: _c2, 3: _c3, 4: _c4, 5: _c5, 6: _c6, 7: _c7, 8: _c8}


def _resposta(rel, etapa):
    r = ler_resposta(etapa)
    esp = ESPERADO[etapa]
    if r is None:
        rel.erro("falta a sua resposta em respostas/e%d.txt" % etapa,
                 "a pergunta: %s" % PERGUNTA[etapa],
                 "grave com: make responder e=%d r=<valor>" % etapa,
                 "🧭 Travou? Não há gabarito para baixar: os tokens de conhecimento vêm do que você mesmo resolve.",
                 "Leia o «Se deu errado» da etapa, rode make conferir e=%d para ver o que falta e peça ajuda na Recepção da Liga (o grupo em que você entra pelo link que o Cogno te envia" % etapa,
                 "no privado ao entrar na Liga): cole essa saída e marque o Oráculo.",
                 "Os colegas ajudam, e o Cogno responde com uma dica enigmática, nunca com a resposta pronta.")
        return
    try:
        igual = int(float(r.replace(",", "."))) == esp
    except ValueError:
        igual = r.strip() == str(esp)
    rel.ok("a sua resposta (%s) confere" % r) if igual \
        else rel.erro("a sua resposta em respostas/e%d.txt (%s) nao confere" % (etapa, r),
                      "a pergunta: %s" % PERGUNTA[etapa])


def conferiu(etapa=None, silencioso=True):
    if etapa in (None, "", "todas"):
        return all([conferiu(n, silencioso) for n, _, _, _ in ETAPAS])
    try:
        etapa = int(etapa)
        assert 1 <= etapa <= len(ETAPAS)
    except (ValueError, AssertionError):
        print("%s❌ Nao conheco a etapa '%s'.%s Use 1 a %d." % (R, etapa, F, len(ETAPAS)))
        return False
    rel = Rel()
    try:
        _CHECKS[etapa](rel)
        _resposta(rel, etapa)
    except Exception as e:                       # noqa: BLE001
        rel.erro("a conferencia parou: %s" % (str(e).splitlines() or [repr(e)])[0][:140],
                 "o ambiente esta no ar? make status")
    if not silencioso:
        print()
        print("%sConferindo a etapa %d%s  %s(%s%s)%s" % (N, etapa, F, C, nome(etapa),
              "" if conta(etapa) else " - extra, nao conta na nota", F))
        print()
        print("\n".join(rel.linhas))
        print()
        if rel.pend:
            print("%s❌ %d pendencia(s) na etapa %d.%s Corrija e confira de novo." % (R, len(rel.pend), etapa, F))
            print("   %sRoteiro: %s/README.md%s" % (C, pasta(etapa), F))
        else:
            print("%s✅ Etapa %d concluida!%s" % (V, etapa, F))
        print()
    return not rel.pend


def conferir(etapa=None):
    conferiu(etapa, silencioso=False)


def main():
    return 0 if conferiu(sys.argv[1] if len(sys.argv) > 1 else "todas", silencioso=False) else 1


if __name__ == "__main__":
    raise SystemExit(main())

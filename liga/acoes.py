# -*- coding: utf-8 -*-
"""Os fluxos de referencia de cada etapa.

Cada acao(N) exercita o ambiente do jeito que a etapa pede e deixa um ESTADO
deterministico (os mesmos pedidos, os mesmos numeros, em qualquer maquina).
E o que o 'make passo e=N' roda e o que o 'make gabarito e=N' roda por voce.

Os pedidos tem ids fixos (e3-01, e3-02 ...) e valores fixos: rodar de novo nao
muda nada (ON CONFLICT nos servicos). Cada acao devolve (observacoes, resposta):
a resposta e o numero que a etapa pede, e que o aluno grava em respostas/eN.txt.
"""
import time
import uuid
import zlib

import httpx

from gerador import extensao_microsservicos as ext
from liga.nucleo import ESTOQUE, PAGAMENTO, PARCEIRO, PEDIDO, PLATAFORMA
from servicos.comum import bd, eventos
from servicos.comum.assinatura import assinar

# O catalogo de produtos e os clientes dos pedidos vem do MOMENTO da Liga
# (lidos de /momento pela extensao; nunca inventados aqui). Carregados sob
# demanda, para nao exigir o momento so para importar este modulo.
_CAT = _CLI = None


def _catalogo():
    global _CAT
    if _CAT is None:
        _CAT = ext.catalogo_curso()
    return _CAT


def _clientes():
    global _CLI
    if _CLI is None:
        _CLI = ext.clientes_curso()
    return _CLI


def _pos(chave, n):
    # posicao estavel (deterministica entre maquinas) a partir do id do pedido
    return zlib.crc32(chave.encode("utf-8")) % n


def _itens_de(pid):
    cat = _catalogo()
    return [{"sku": cat[_pos(pid, len(cat))]["sku"], "quantidade": 1}]


def _cliente_de(pid):
    cli = _clientes()
    return cli[_pos(pid, len(cli))]["id"]

LOTES = {
    1: [("e1-01", 120.0), ("e1-02", 130.0), ("e1-03", 140.0)],
    2: [("e2-01", 50.0), ("e2-02", 60.0)],
    3: [("e3-01", 70.0), ("e3-02", 80.0), ("e3-03", 90.0)],
    4: [("e4-01", 100.0)],
    6: [("e6-01", 40.0, "LIGA10"), ("e6-02", 45.0, None)],
    7: [("e7-%02d" % i, 10.0) for i in range(1, 7)],
    8: [("e8-%02d" % i, 100.0 + i * 10) for i in range(1, 6)],
}
EVENTO_E5 = "e5-evento-fixo"


def _novo(pid, valor, modo, cupom=None):
    # o produto (SKU) e o cliente vem do catalogo do momento da Liga
    corpo = {"pedido_id": pid, "valor_total": valor, "itens": _itens_de(pid),
             "cliente_id": _cliente_de(pid)}
    if cupom is not None:
        corpo["cupom"] = cupom
    return httpx.post(PEDIDO + "/pedidos", params={"modo": modo}, json=corpo, timeout=10)


def _modo(url, fora):
    httpx.post(url + "/modo", params={"fora": fora}, timeout=10)


def _esperar(pid, status, limite=20):
    fim = time.time() + limite
    while time.time() < fim:
        r = httpx.get(PEDIDO + "/pedidos/" + pid, timeout=10)
        if r.status_code == 200 and r.json().get("status") == status:
            return True
        time.sleep(0.5)
    return False


def _esperar_plataforma(ids, limite=20):
    fim = time.time() + limite
    while time.time() < fim:
        achados = bd.um("SELECT count(*) FROM plataforma.pedidos WHERE pedido_id = ANY(%s)", (ids,))
        if achados == len(ids):
            return True
        time.sleep(0.5)
    return False


def e1():
    """Os limites: a compra sincrona feliz, passando por estoque e pagamento."""
    for pid, valor in LOTES[1]:
        _novo(pid, valor, "sync")
    soma = sum(v for _, v in LOTES[1])
    return {"pedidos": [p for p, _ in LOTES[1]], "soma_cobrada": soma}, int(soma)


def e2():
    """A cascata: com o pagamento fora, o pedido sincrono falha e NADA fica
    pela metade (a reserva e solta)."""
    _modo(PAGAMENTO, True)
    for pid, valor in LOTES[2]:
        try:
            _novo(pid, valor, "sync")
        except httpx.HTTPError:
            pass
    _modo(PAGAMENTO, False)
    penduradas = bd.um("SELECT count(*) FROM estoque.reserva WHERE pedido_id = ANY(%s) AND status = 'reservado'",
                       ([p for p, _ in LOTES[2]],))
    return {"pedidos": [p for p, _ in LOTES[2]], "reservas_penduradas": penduradas}, int(penduradas)


def e3():
    """Assincrono: com o pagamento fora, o pedido e ACEITO (202) e concluido
    depois, quando o pagamento volta."""
    _modo(PAGAMENTO, True)
    aceitos = 0
    for pid, valor in LOTES[3]:
        if _novo(pid, valor, "async").status_code == 202:
            aceitos += 1
    _modo(PAGAMENTO, False)
    for pid, _ in LOTES[3]:
        _esperar(pid, "concluido")
    return {"aceitos_com_pagamento_fora": aceitos}, int(aceitos)


def e4():
    """Webhooks: o pedido conclui e avisa o parceiro, assinado. Um aviso
    forjado e recusado com 401."""
    pid = LOTES[4][0][0]
    _novo(pid, LOTES[4][0][1], "sync")
    corpo = '{"pedido_id": "%s", "status": "concluido", "valor_total": 1.0}' % pid
    forjado = httpx.post(PARCEIRO + "/avisos", content=corpo.encode(),
                         headers={"X-Assinatura": "forjado"}, timeout=10)
    return {"pedido": pid, "aviso_forjado": forjado.status_code}, int(forjado.status_code)


def e5():
    """Duplicado e fora de ordem: o MESMO evento chega 3 vezes, e cobra 1."""
    pid = "e5-01"
    for _ in range(3):
        eventos.publicar(eventos.PAGAMENTOS, pid,
                         {"evento_id": EVENTO_E5, "pedido_id": pid, "valor": 55.0, "versao": 1, "cupom": None})
    fim = time.time() + 15
    while time.time() < fim and not bd.um("SELECT count(*) FROM pagamento.cobranca WHERE pedido_id = %s", (pid,)):
        time.sleep(0.5)
    cobrancas = bd.um("SELECT count(*) FROM pagamento.cobranca WHERE pedido_id = %s", (pid,))
    return {"pedido": pid, "entregas": 3, "cobrancas": cobrancas}, int(cobrancas)


def e6():
    """Versao de esquema: um pedido v2 (com cupom) e um v1 (sem). A plataforma
    le os dois; o registro de esquemas tem as duas versoes."""
    for linha in LOTES[6]:
        pid, valor, cupom = linha
        _novo(pid, valor, "async", cupom=cupom)
    for linha in LOTES[6]:
        _esperar(linha[0], "concluido")
    _esperar_plataforma([l[0] for l in LOTES[6]])
    versao = bd.um("SELECT versao FROM plataforma.pedidos WHERE pedido_id = 'e6-01'")
    return {"e6-01_versao": versao, "cupom": "LIGA10"}, int(versao or 0)


def e7():
    """Resiliencia: com o estoque fora, o disjuntor abre depois de algumas
    falhas e o pedido passa a falhar RAPIDO, sem travar a loja."""
    _modo(ESTOQUE, True)
    for pid, valor in LOTES[7]:
        try:
            _novo(pid, valor, "sync")
        except httpx.HTTPError:
            pass
    _modo(ESTOQUE, False)
    c = bd.consulta("SELECT falhas, ja_abriu FROM pedido.circuito WHERE servico = 'estoque'")[0]
    return {"disjuntor_abriu": c["ja_abriu"], "falhas_ate_abrir": 3}, 3


def e8():
    """Do servico ao dado: 5 pedidos assincronos. Pela outbox, todo pedido
    gravado vira um evento, e todos chegam a plataforma."""
    for pid, valor in LOTES[8]:
        _novo(pid, valor, "async")
    ids = [p for p, _ in LOTES[8]]
    for pid in ids:
        _esperar(pid, "concluido")
    _esperar_plataforma(ids)
    na_plataforma = bd.um("SELECT count(*) FROM plataforma.pedidos WHERE pedido_id = ANY(%s)", (ids,))
    return {"pedidos": len(ids), "na_plataforma": na_plataforma}, int(na_plataforma)


ACOES = {1: e1, 2: e2, 3: e3, 4: e4, 5: e5, 6: e6, 7: e7, 8: e8}


def rodar(etapa):
    return ACOES[etapa]()

# -*- coding: utf-8 -*-
"""
Roda a trilha inteira do zero, do jeito que o aluno faria, e confere.
Ferramenta de quem MANTEM o repositorio (roda no container lab):

    make testar-trilha

Zera o estado (as tabelas dos servicos e as respostas), e entao, para cada
etapa, na ordem: confere que a prova FALHA antes (nada feito), roda o gabarito
(o fluxo de referencia + a resposta, que so existe no
repositorio privado de provas) e confere que a prova PASSA depois.
"""
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from liga.conferir import conferiu                 # noqa: E402
from liga.etapas import ETAPAS                      # noqa: E402
from liga.nucleo import C, F, R, V, RESPOSTAS       # noqa: E402
from servicos.comum import bd                       # noqa: E402


def zerar():
    bd.executar("TRUNCATE pedido.pedido, pedido.outbox")
    bd.executar("UPDATE pedido.circuito SET estado='fechado', falhas=0, aberto_em=NULL, ja_abriu=false")
    bd.executar("TRUNCATE estoque.reserva")
    bd.executar("UPDATE estoque.config SET fora=false WHERE id=1")
    bd.executar("TRUNCATE pagamento.cobranca, pagamento.processados")
    bd.executar("UPDATE pagamento.config SET fora=false WHERE id=1")
    bd.executar("TRUNCATE parceiro.notificacao, parceiro.recusada")
    bd.executar("TRUNCATE plataforma.pedidos, plataforma.processados")
    if os.path.isdir(RESPOSTAS):
        for nome in os.listdir(RESPOSTAS):
            os.remove(os.path.join(RESPOSTAS, nome))


def main():
    so_reprova = "--so-reprova" in sys.argv
    if not so_reprova:
        from liga.gabarito import aplicar     # vem do repositorio privado
    zerar()
    for n, nome, _, _ in ETAPAS:
        if conferiu(n):
            print("%s❌ a prova da etapa %d passa ANTES de a etapa ser feita%s" % (R, n, F))
            return 1
        if so_reprova:
            print("%s✅ etapa %d: %s (reprova sem nada feito)%s" % (V, n, nome, F), flush=True)
            continue
        if not aplicar(n, conferir_depois=False):
            print("%s❌ o gabarito da etapa %d (%s) falhou%s" % (R, n, nome, F))
            return 1
        if not conferiu(n):
            print("%s❌ a etapa %d (%s) nao passou depois do gabarito%s" % (R, n, nome, F))
            return 1
        print("%s✅ etapa %d: %s (vermelha antes, verde depois)%s" % (V, n, nome, F), flush=True)
    print()
    if so_reprova:
        print("%s✅ as %d etapas reprovam sem nada feito.%s" % (V, len(ETAPAS), F))
    else:
        print("%s✅ trilha completa: as %d etapas passaram do zero.%s" % (V, len(ETAPAS), F))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

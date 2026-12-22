# -*- coding: utf-8 -*-
"""j3: o faturamento infla porque ha um evento por item, cada um com o total do pedido."""
from liga.cenarios import Recusa
from servicos.comum import bd

# (pedido, valor_total do pedido, quantos itens -> quantas linhas repetidas)
PEDIDOS = [("jf-A", 100.0, 3), ("jf-B", 250.0, 1), ("jf-C", 90.0, 2)]
ESPERADO = sum(v for _, v, _ in PEDIDOS)          # 440: cada pedido contado UMA vez


def abrir():
    bd.executar("CREATE SCHEMA IF NOT EXISTS chamados")
    bd.executar("DROP TABLE IF EXISTS chamados.eventos_itens, chamados.faturamento")
    bd.executar("""CREATE TABLE chamados.eventos_itens (
        pedido_id text NOT NULL, item_seq int NOT NULL, valor_total numeric NOT NULL,
        PRIMARY KEY (pedido_id, item_seq))""")
    for pid, valor, itens in PEDIDOS:
        for seq in range(1, itens + 1):
            bd.executar("INSERT INTO chamados.eventos_itens (pedido_id, item_seq, valor_total) VALUES (%s, %s, %s)",
                        (pid, seq, valor))


def desfazer():
    bd.executar("DROP TABLE IF EXISTS chamados.eventos_itens, chamados.faturamento")


def conferir(aberto_em):
    r = []
    if bd.um("SELECT to_regclass('chamados.eventos_itens') IS NULL"):
        raise Recusa("a tabela chamados.eventos_itens sumiu: abra o chamado de novo (make cenario c=j3)")
    if bd.um("SELECT to_regclass('chamados.faturamento') IS NULL"):
        r.append((False, "o script ainda não rodou: rode make rodar f=chamados/j3.py"))
        return r
    total = bd.um("SELECT total FROM chamados.faturamento LIMIT 1")
    if total is None:
        r.append((False, "chamados.faturamento esta vazia: rode make rodar f=chamados/j3.py"))
        return r
    total = float(total)
    if abs(total - ESPERADO) < 0.001:
        r.append((True, "o faturamento bate: R$ %.2f (cada pedido contado uma vez)" % ESPERADO))
    elif abs(total - sum(v * i for _, v, i in PEDIDOS)) < 0.001:
        r.append((False, "o total (R$ %.2f) conta o valor do pedido uma vez por item: esta inflado" % total))
    else:
        r.append((False, "o total (R$ %.2f) ainda não bate com o faturamento dos pedidos (cada pedido uma vez)" % total))
    return r

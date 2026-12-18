# -*- coding: utf-8 -*-
"""p2: o mesmo pedido e cobrado duas vezes (evento repetido, sem deduplicacao)."""
from liga.cenarios import Recusa
from servicos.comum import bd

# (evento_id, pedido_id, valor, tentativa) -> as retentativas repetem o evento_id
EVENTOS = [
    ("ev-A", "pp-A", 100.0, 1),
    ("ev-A", "pp-A", 100.0, 2),     # retentativa do mesmo evento
    ("ev-B", "pp-B", 250.0, 1),
    ("ev-C", "pp-C", 90.0, 1),
    ("ev-C", "pp-C", 90.0, 2),      # retentativa do mesmo evento
]
ESPERADO = 100.0 + 250.0 + 90.0     # 440: cada pedido cobrado UMA vez
PEDIDOS = 3


def abrir():
    bd.executar("CREATE SCHEMA IF NOT EXISTS chamados")
    bd.executar("DROP TABLE IF EXISTS chamados.pagamentos_evento, chamados.cobrancas_dedup, chamados.cobranca_total")
    bd.executar("""CREATE TABLE chamados.pagamentos_evento (
        evento_id text NOT NULL, pedido_id text NOT NULL, valor numeric NOT NULL, tentativa int NOT NULL,
        PRIMARY KEY (evento_id, tentativa))""")
    for ev, pid, valor, tentativa in EVENTOS:
        bd.executar("INSERT INTO chamados.pagamentos_evento (evento_id, pedido_id, valor, tentativa) "
                    "VALUES (%s, %s, %s, %s)", (ev, pid, valor, tentativa))


def desfazer():
    bd.executar("DROP TABLE IF EXISTS chamados.pagamentos_evento, chamados.cobrancas_dedup, chamados.cobranca_total")


def conferir(aberto_em):
    r = []
    if bd.um("SELECT to_regclass('chamados.pagamentos_evento') IS NULL"):
        raise Recusa("a tabela chamados.pagamentos_evento sumiu: abra o chamado de novo (make cenario c=p2)")
    if bd.um("SELECT to_regclass('chamados.cobranca_total') IS NULL"):
        r.append((False, "o script ainda nao rodou: rode make rodar f=chamados/p2.py"))
        return r
    linha = bd.consulta("SELECT total, cobrancas FROM chamados.cobranca_total LIMIT 1")
    if not linha:
        r.append((False, "chamados.cobranca_total esta vazia: rode make rodar f=chamados/p2.py"))
        return r
    total = float(linha[0]["total"])
    if bd.um("SELECT to_regclass('chamados.cobrancas_dedup') IS NULL"):
        r.append((False, "falta a tabela chamados.cobrancas_dedup (uma linha por pedido cobrado)"))
        return r
    linhas = bd.um("SELECT count(*) FROM chamados.cobrancas_dedup")
    pedidos = bd.um("SELECT count(DISTINCT pedido_id) FROM chamados.cobrancas_dedup")
    if linhas != pedidos:
        r.append((False, "ha %d cobrancas para %d pedidos: o mesmo pedido foi cobrado mais de uma vez" % (linhas, pedidos)))
        return r
    if pedidos != PEDIDOS:
        r.append((False, "ha %d pedidos cobrados, e o esperado e %d" % (pedidos, PEDIDOS)))
        return r
    inflado = sum(v for _, _, v, _ in EVENTOS)       # 630: conta as retentativas
    if abs(total - ESPERADO) < 0.001:
        r.append((True, "cada pedido foi cobrado uma vez: R$ %.2f" % ESPERADO))
    elif abs(total - inflado) < 0.001:
        r.append((False, "o total (R$ %.2f) conta a retentativa de novo: esta inflado (o certo e R$ %.2f)" % (total, ESPERADO)))
    else:
        r.append((False, "o total (R$ %.2f) nao bate com o esperado (R$ %.2f)" % (total, ESPERADO)))
    return r

# -*- coding: utf-8 -*-
"""
Chamado p2: cobrar os pedidos a partir dos eventos de pagamento.

Le chamados.pagamentos_evento, grava uma cobranca por pedido em
chamados.cobrancas_dedup e o total em chamados.cobranca_total. Rode:

    make rodar f=chamados/p2.py
"""
from servicos.comum import bd

bd.executar("DROP TABLE IF EXISTS chamados.cobrancas_dedup")
bd.executar("CREATE TABLE chamados.cobrancas_dedup (pedido_id text, valor numeric NOT NULL)")
bd.executar("DROP TABLE IF EXISTS chamados.cobranca_total")
bd.executar("CREATE TABLE chamados.cobranca_total (total numeric NOT NULL, cobrancas int NOT NULL)")

# BUG: uma cobranca por LINHA, sem deduplicar pelo evento_id. As retentativas
# (mesmo evento_id, so muda a tentativa) viram cobranca de novo e inflam o total.
eventos = bd.consulta("SELECT evento_id, pedido_id, valor FROM chamados.pagamentos_evento ORDER BY evento_id, tentativa")
for e in eventos:
    bd.executar("INSERT INTO chamados.cobrancas_dedup (pedido_id, valor) VALUES (%s, %s)",
                (e["pedido_id"], e["valor"]))

total = bd.um("SELECT sum(valor) FROM chamados.cobrancas_dedup")
n = bd.um("SELECT count(*) FROM chamados.cobrancas_dedup")
bd.executar("INSERT INTO chamados.cobranca_total (total, cobrancas) VALUES (%s, %s)", (total, n))
print("Total cobrado: R$ %.2f em %d cobrancas" % (float(total), n))

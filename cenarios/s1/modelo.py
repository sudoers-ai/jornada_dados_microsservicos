# -*- coding: utf-8 -*-
"""
Chamado s1: reconciliar os pedidos ate o lake (padrao outbox).

Fonte: chamados.pedidos_fonte. Eventos ja publicados: chamados.outbox_evento.
Lake: chamados.lake_entregue. Rode:

    make rodar f=chamados/s1.py
"""
from servicos.comum import bd

# refaz a entrega do zero a cada execucao
bd.executar("DROP TABLE IF EXISTS chamados.lake_entregue")
bd.executar("CREATE TABLE chamados.lake_entregue (pedido_id text NOT NULL, valor numeric NOT NULL, evento_id text)")

# BUG: copia a outbox direto para o lake. Os pedidos SEM evento (perdidos na
# origem) nunca entram, e o evento DUPLICADO entra duas vezes. Falta criar o
# que se perdeu e entregar de forma idempotente.
eventos = bd.consulta("SELECT evento_id, pedido_id, valor FROM chamados.outbox_evento ORDER BY id")
for e in eventos:
    bd.executar("INSERT INTO chamados.lake_entregue (pedido_id, valor, evento_id) VALUES (%s, %s, %s)",
                (e["pedido_id"], e["valor"], e["evento_id"]))

print("Entregues %d evento(s) ao lake." % len(eventos))

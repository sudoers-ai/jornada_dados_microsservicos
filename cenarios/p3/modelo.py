# -*- coding: utf-8 -*-
"""
Chamado p3: consumir os eventos de pedido (duas versoes) para o lake.

Le chamados.eventos_versao (payloads v1 e v2) e grava cada pedido em
chamados.lake_versao. Rode:

    make rodar f=chamados/p3.py
"""
from servicos.comum import bd

bd.executar("DROP TABLE IF EXISTS chamados.lake_versao")
bd.executar("""CREATE TABLE chamados.lake_versao (
    pedido_id text PRIMARY KEY, valor numeric NOT NULL, cupom text)""")

eventos = bd.consulta("SELECT payload FROM chamados.eventos_versao ORDER BY id")
for e in eventos:
    d = e["payload"]
    # BUG: assume que todo evento tem 'cupom'. Os eventos v1 (antigos) nao tem,
    # e payload["cupom"] estoura com KeyError: os pedidos antigos nao entram.
    cupom = d["cupom"]
    bd.executar("""INSERT INTO chamados.lake_versao (pedido_id, valor, cupom) VALUES (%s, %s, %s)
                   ON CONFLICT (pedido_id) DO UPDATE SET valor = EXCLUDED.valor, cupom = EXCLUDED.cupom""",
                (d["pedido_id"], d["valor"], cupom))
    print("gravado %s (v%s)" % (d["pedido_id"], d.get("versao")))
print("Lake atualizado.")

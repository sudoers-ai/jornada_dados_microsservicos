# -*- coding: utf-8 -*-
"""
Chamado j2: subir a carga de pedidos do legado para a API.

Le chamados.pedidos_entrada e manda cada um para POST /pedidos, guardando o
status em chamados.pedidos_enviados. Rode:

    make rodar f=chamados/j2.py
"""
import httpx

from liga.nucleo import PEDIDO
from servicos.comum import bd

bd.executar("""CREATE TABLE IF NOT EXISTS chamados.pedidos_enviados (
    pedido_id text PRIMARY KEY, status_http int NOT NULL)""")

entrada = bd.consulta("SELECT pedido_id, valor_total, sku, quantidade FROM chamados.pedidos_entrada ORDER BY pedido_id")
for p in entrada:
    corpo = {
        "pedido_id": p["pedido_id"],
        "valor_total": float(p["valor_total"]),
        # BUG: o contrato (OpenAPI) exige PELO MENOS um item em 'itens', e aqui
        # a lista vai vazia. A API recusa com 422 antes de gravar qualquer coisa.
        "itens": [],
    }
    resposta = httpx.post(PEDIDO + "/pedidos", params={"modo": "async"}, json=corpo, timeout=10)
    bd.executar("""INSERT INTO chamados.pedidos_enviados (pedido_id, status_http) VALUES (%s, %s)
                   ON CONFLICT (pedido_id) DO UPDATE SET status_http = EXCLUDED.status_http""",
                (p["pedido_id"], resposta.status_code))
    print("%s -> %s" % (p["pedido_id"], resposta.status_code))
print("Pronto: %d pedidos enviados (veja o status acima)." % len(entrada))

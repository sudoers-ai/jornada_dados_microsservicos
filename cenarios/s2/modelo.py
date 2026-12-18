# -*- coding: utf-8 -*-
"""
Chamado s2: reservar o lote no estoque.

Le chamados.lote_reservas, tenta a reserva no estoque e grava o resultado em
chamados.lote_resultado, com o total de chamadas em chamados.lote_metrica. Rode:

    make rodar f=chamados/s2.py
"""
import httpx

from liga.nucleo import ESTOQUE
from servicos.comum import bd

bd.executar("DROP TABLE IF EXISTS chamados.lote_resultado")
bd.executar("CREATE TABLE chamados.lote_resultado (pedido_id text PRIMARY KEY, status text NOT NULL)")
bd.executar("DROP TABLE IF EXISTS chamados.lote_metrica")
bd.executar("CREATE TABLE chamados.lote_metrica (chamadas int NOT NULL)")

chamadas = 0
lote = bd.consulta("SELECT pedido_id, sku, quantidade FROM chamados.lote_reservas ORDER BY pedido_id")
for item in lote:
    ok = False
    # BUG: tenta cada item 3 vezes, sem disjuntor. Com o estoque fora do ar,
    # isso martela o servico (3 x N chamadas) em vez de desistir rapido.
    for _tentativa in range(3):
        try:
            chamadas += 1
            resposta = httpx.post(ESTOQUE + "/reservas", timeout=2.0,
                                  json={"pedido_id": item["pedido_id"],
                                        "itens": [{"sku": item["sku"], "quantidade": item["quantidade"]}]})
            if resposta.status_code == 201:
                ok = True
                break
        except httpx.HTTPError:
            pass
    bd.executar("""INSERT INTO chamados.lote_resultado (pedido_id, status) VALUES (%s, %s)
                   ON CONFLICT (pedido_id) DO UPDATE SET status = EXCLUDED.status""",
                (item["pedido_id"], "reservado" if ok else "falhou"))

bd.executar("INSERT INTO chamados.lote_metrica (chamadas) VALUES (%s)", (chamadas,))
print("Lote processado: %d chamadas ao estoque" % chamadas)

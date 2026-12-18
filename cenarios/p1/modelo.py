# -*- coding: utf-8 -*-
"""
Chamado p1: reenviar ao parceiro os avisos da fila chamados.fila_avisos.

Le a fila em ordem, assina e manda cada aviso, guardando o status em
chamados.avisos_saida. Rode:

    make rodar f=chamados/p1.py
"""
import json

import httpx

from liga.nucleo import PARCEIRO
from servicos.comum import bd
from servicos.comum.assinatura import assinar          # le WEBHOOK_SEGREDO do ambiente

bd.executar("""CREATE TABLE IF NOT EXISTS chamados.avisos_saida (
    pedido_id text PRIMARY KEY, status_http int NOT NULL)""")

fila = bd.consulta("SELECT pedido_id, valor_total FROM chamados.fila_avisos ORDER BY ordem")

# BUG: um unico try para o lote inteiro. A mensagem ruim (valor_total nulo)
# estoura em float(None), o laco morre AQUI e as mensagens depois dela nunca
# saem. A fila entope: uma mensagem presa segura todas as de tras.
for m in fila:
    corpo = json.dumps({"pedido_id": m["pedido_id"], "status": "concluido",
                        "valor_total": float(m["valor_total"])})
    resposta = httpx.post(PARCEIRO + "/avisos", content=corpo.encode("utf-8"),
                          headers={"X-Assinatura": assinar(corpo), "Content-Type": "application/json"}, timeout=10)
    bd.executar("""INSERT INTO chamados.avisos_saida (pedido_id, status_http) VALUES (%s, %s)
                   ON CONFLICT (pedido_id) DO UPDATE SET status_http = EXCLUDED.status_http""",
                (m["pedido_id"], resposta.status_code))
    print("%s -> %s" % (m["pedido_id"], resposta.status_code))
print("Fila processada.")

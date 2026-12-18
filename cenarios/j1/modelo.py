# -*- coding: utf-8 -*-
"""
Chamado j1: reenviar ao parceiro os avisos que ficaram para tras.

Le chamados.avisos_pendentes, assina cada aviso e manda para o parceiro,
guardando o status em chamados.avisos_enviados. Rode:

    make rodar f=chamados/j1.py
"""
import hashlib
import hmac
import json

import httpx

from liga.nucleo import PARCEIRO
from servicos.comum import bd

# BUG: este nao e o segredo que a Liga usa para assinar os webhooks.
# Por isso o parceiro recusa todos os avisos com 401.
SEGREDO = "senha-que-estava-no-chat"


def assinar(corpo):
    return hmac.new(SEGREDO.encode("utf-8"), corpo.encode("utf-8"), hashlib.sha256).hexdigest()


bd.executar("""CREATE TABLE IF NOT EXISTS chamados.avisos_enviados (
    pedido_id text PRIMARY KEY, status_http int NOT NULL)""")

pendentes = bd.consulta("SELECT pedido_id, valor_total FROM chamados.avisos_pendentes ORDER BY pedido_id")
for p in pendentes:
    corpo = json.dumps({"pedido_id": p["pedido_id"], "status": "concluido",
                        "valor_total": float(p["valor_total"])})
    resposta = httpx.post(PARCEIRO + "/avisos", content=corpo.encode("utf-8"),
                          headers={"X-Assinatura": assinar(corpo), "Content-Type": "application/json"}, timeout=10)
    bd.executar("""INSERT INTO chamados.avisos_enviados (pedido_id, status_http) VALUES (%s, %s)
                   ON CONFLICT (pedido_id) DO UPDATE SET status_http = EXCLUDED.status_http""",
                (p["pedido_id"], resposta.status_code))
    print("%s -> %s" % (p["pedido_id"], resposta.status_code))
print("Pronto: %d avisos enviados (veja o status acima)." % len(pendentes))

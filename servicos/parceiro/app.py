# -*- coding: utf-8 -*-
"""Servico do PARCEIRO (externo). Dono do schema 'parceiro'.

Recebe o aviso de que um pedido foi concluido. So aceita o aviso que vier
com a ASSINATURA certa (HMAC no cabecalho X-Assinatura). Um aviso forjado,
ou adulterado no caminho, e recusado com 401 e fica registrado. E a etapa 4.
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI, Header, HTTPException, Request

from servicos.comum import bd
from servicos.comum.assinatura import confere


def preparar_schema():
    bd.esperar_banco()
    bd.executar("CREATE SCHEMA IF NOT EXISTS parceiro")
    bd.executar("""CREATE TABLE IF NOT EXISTS parceiro.notificacao (
        id bigserial PRIMARY KEY, pedido_id text NOT NULL,
        corpo jsonb NOT NULL, recebido_em timestamptz NOT NULL DEFAULT now())""")
    bd.executar("""CREATE TABLE IF NOT EXISTS parceiro.recusada (
        id bigserial PRIMARY KEY, motivo text NOT NULL,
        corpo text, recebido_em timestamptz NOT NULL DEFAULT now())""")


@asynccontextmanager
async def ciclo(app):
    preparar_schema()
    yield


app = FastAPI(title="Parceiro externo", lifespan=ciclo)


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/avisos")
async def avisos(request: Request, x_assinatura: str = Header(default=None)):
    corpo = await request.body()
    if not confere(corpo, x_assinatura):
        bd.executar("INSERT INTO parceiro.recusada (motivo, corpo) VALUES ('assinatura invalida', %s)",
                    (corpo.decode("utf-8", "replace"),))
        raise HTTPException(status_code=401, detail="assinatura invalida")
    import json
    dado = json.loads(corpo)
    bd.executar("INSERT INTO parceiro.notificacao (pedido_id, corpo) VALUES (%s, %s)",
                (dado["pedido_id"], json.dumps(dado)))
    return {"recebido": True, "pedido_id": dado["pedido_id"]}


@app.get("/notificacoes/{pedido_id}")
def ver(pedido_id: str):
    return {"pedido_id": pedido_id,
            "recebidas": bd.um("SELECT count(*) FROM parceiro.notificacao WHERE pedido_id = %s", (pedido_id,))}

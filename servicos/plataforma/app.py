# -*- coding: utf-8 -*-
"""Servico da PLATAFORMA DE DADOS. Dono do schema 'plataforma'.

Consome os eventos de negocio ('plataforma-eventos') e grava uma linha por
pedido no lake. Guarda um REGISTRO DE ESQUEMAS: a versao 1 do evento e a
versao 2 (com o campo 'cupom'). Le as duas, porque a v2 so acrescentou um
campo opcional - compativel para tras. E as etapas 6 e 8.
"""
import json
import threading
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI

from servicos.comum import bd, eventos

_parar = threading.Event()

ESQUEMA_V1 = {"campos": ["pedido_id", "status", "valor_total"]}
ESQUEMA_V2 = {"campos": ["pedido_id", "status", "valor_total", "cupom"]}


def preparar_schema():
    bd.esperar_banco()
    bd.executar("CREATE SCHEMA IF NOT EXISTS plataforma")
    bd.executar("""CREATE TABLE IF NOT EXISTS plataforma.pedidos (
        pedido_id text PRIMARY KEY, status text NOT NULL, valor_total numeric NOT NULL,
        cupom text, cliente_id bigint, versao int NOT NULL DEFAULT 1,
        recebido_em timestamptz NOT NULL DEFAULT now())""")
    bd.executar("""CREATE TABLE IF NOT EXISTS plataforma.processados (
        evento_id text PRIMARY KEY, recebido_em timestamptz NOT NULL DEFAULT now())""")
    bd.executar("""CREATE TABLE IF NOT EXISTS plataforma.esquemas (
        nome text NOT NULL, versao int NOT NULL, definicao jsonb NOT NULL,
        compativel boolean NOT NULL DEFAULT true, PRIMARY KEY (nome, versao))""")
    bd.executar("""INSERT INTO plataforma.esquemas (nome, versao, definicao, compativel)
        VALUES ('pedido-evento', 1, %s, true), ('pedido-evento', 2, %s, true)
        ON CONFLICT (nome, versao) DO NOTHING""",
        (json.dumps(ESQUEMA_V1), json.dumps(ESQUEMA_V2)))


def gravar(dado):
    """Le o evento em qualquer versao: a v1 nao tem 'cupom', e tudo bem."""
    bd.executar("""INSERT INTO plataforma.pedidos (pedido_id, status, valor_total, cupom, cliente_id, versao)
                   VALUES (%s, %s, %s, %s, %s, %s)
                   ON CONFLICT (pedido_id) DO UPDATE SET status = EXCLUDED.status""",
                (dado["pedido_id"], dado["status"], dado["valor_total"],
                 dado.get("cupom"), dado.get("cliente_id"), dado.get("versao", 1)))


def laco_consumidor():
    c = eventos.consumidor("plataforma", [eventos.PLATAFORMA])
    try:
        while not _parar.is_set():
            msg = c.poll(1.0)
            if msg is None or msg.error():
                continue
            dado = eventos.ler(msg)
            evento_id = dado["evento_id"]
            ja = bd.um("SELECT 1 FROM plataforma.processados WHERE evento_id = %s", (evento_id,))
            if not ja:
                gravar(dado)
                bd.executar("INSERT INTO plataforma.processados (evento_id) VALUES (%s) "
                            "ON CONFLICT DO NOTHING", (evento_id,))
            c.commit(msg)
    finally:
        c.close()


@asynccontextmanager
async def ciclo(app):
    preparar_schema()
    threading.Thread(target=laco_consumidor, daemon=True).start()
    yield
    _parar.set()


app = FastAPI(title="Plataforma de dados", lifespan=ciclo)


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/pedidos")
def pedidos():
    return bd.consulta("SELECT count(*) AS total, coalesce(sum(valor_total), 0) AS valor FROM plataforma.pedidos")[0]

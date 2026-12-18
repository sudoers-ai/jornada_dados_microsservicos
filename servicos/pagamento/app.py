# -*- coding: utf-8 -*-
"""Servico de PAGAMENTO. Dono do schema 'pagamento'.

Faz duas coisas:
  - cobra de forma SINCRONA (POST /cobrancas), usado nas etapas 1 e 2;
  - consome o topico 'pagamentos' de forma ASSINCRONA e, para cada pedido,
    cobra UMA vez (idempotente por evento_id) e avisa de volta no topico
    'concluidos'. E o coracao das etapas 3 e 5.
"""
import threading
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException

from servicos.comum import bd, eventos
from servicos.comum.modelos import Cobranca

_parar = threading.Event()


def preparar_schema():
    bd.esperar_banco()
    bd.executar("CREATE SCHEMA IF NOT EXISTS pagamento")
    bd.executar("""CREATE TABLE IF NOT EXISTS pagamento.cobranca (
        pedido_id text PRIMARY KEY,
        valor numeric NOT NULL,
        status text NOT NULL DEFAULT 'aprovado',
        criado_em timestamptz NOT NULL DEFAULT now())""")
    # a memoria do consumidor: cada evento ja processado, para nao cobrar de novo
    bd.executar("""CREATE TABLE IF NOT EXISTS pagamento.processados (
        evento_id text PRIMARY KEY, processado_em timestamptz NOT NULL DEFAULT now())""")
    bd.executar("""CREATE TABLE IF NOT EXISTS pagamento.config (
        id int PRIMARY KEY DEFAULT 1, fora boolean NOT NULL DEFAULT false)""")
    bd.executar("INSERT INTO pagamento.config (id, fora) VALUES (1, false) ON CONFLICT (id) DO NOTHING")


def esta_fora():
    return bool(bd.um("SELECT fora FROM pagamento.config WHERE id = 1"))


def cobrar(pedido_id, valor):
    """Grava a cobranca. ON CONFLICT: se ja existe, nao cobra de novo."""
    bd.executar("""INSERT INTO pagamento.cobranca (pedido_id, valor, status)
                   VALUES (%s, %s, 'aprovado') ON CONFLICT (pedido_id) DO NOTHING""",
                (pedido_id, valor))


def laco_consumidor():
    c = eventos.consumidor("pagamento", [eventos.PAGAMENTOS])
    try:
        while not _parar.is_set():
            if esta_fora():                       # pagamento fora do ar: nao consome, as mensagens esperam
                time.sleep(0.5)
                continue
            msg = c.poll(1.0)
            if msg is None or msg.error():
                continue
            dado = eventos.ler(msg)
            evento_id = dado["evento_id"]
            # idempotencia: ja vi este evento? entao nao cobro de novo (etapa 5)
            ja = bd.um("SELECT 1 FROM pagamento.processados WHERE evento_id = %s", (evento_id,))
            if not ja:
                cobrar(dado["pedido_id"], dado["valor"])
                bd.executar("INSERT INTO pagamento.processados (evento_id) VALUES (%s) "
                            "ON CONFLICT DO NOTHING", (evento_id,))
                eventos.publicar(eventos.CONCLUIDOS, dado["pedido_id"], {
                    "evento_id": evento_id, "pedido_id": dado["pedido_id"], "valor": dado["valor"]})
            c.commit(msg)
    finally:
        c.close()


@asynccontextmanager
async def ciclo(app):
    preparar_schema()
    t = threading.Thread(target=laco_consumidor, daemon=True)
    t.start()
    yield
    _parar.set()


app = FastAPI(title="Pagamento da Liga", lifespan=ciclo)


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/modo")
def modo(fora: bool):
    bd.executar("UPDATE pagamento.config SET fora = %s WHERE id = 1", (fora,))
    return {"fora": fora}


@app.post("/cobrancas", status_code=201)
def cobranca_sincrona(c: Cobranca):
    if esta_fora():
        raise HTTPException(status_code=503, detail="pagamento indisponivel")
    cobrar(c.pedido_id, c.valor)
    return {"pedido_id": c.pedido_id, "status": "aprovado"}


@app.get("/cobrancas/{pedido_id}")
def ver(pedido_id: str):
    linhas = bd.consulta("SELECT pedido_id, status FROM pagamento.cobranca WHERE pedido_id = %s", (pedido_id,))
    if not linhas:
        raise HTTPException(status_code=404, detail="sem cobranca")
    return linhas[0]

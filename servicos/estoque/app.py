# -*- coding: utf-8 -*-
"""Servico de ESTOQUE. Dono do schema 'estoque'.

Reserva itens para um pedido e sabe desfazer a reserva (compensacao), quando
a compra nao vai para frente. E o unico dono da tabela estoque.reserva:
nenhum outro servico a enxerga.
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException

from servicos.comum import bd
from servicos.comum.modelos import Reserva


def preparar_schema():
    bd.esperar_banco()
    bd.executar("CREATE SCHEMA IF NOT EXISTS estoque")
    bd.executar("""CREATE TABLE IF NOT EXISTS estoque.reserva (
        pedido_id text PRIMARY KEY,
        itens jsonb NOT NULL,
        status text NOT NULL DEFAULT 'reservado',
        criado_em timestamptz NOT NULL DEFAULT now())""")
    bd.executar("""CREATE TABLE IF NOT EXISTS estoque.config (
        id int PRIMARY KEY DEFAULT 1, fora boolean NOT NULL DEFAULT false)""")
    bd.executar("INSERT INTO estoque.config (id, fora) VALUES (1, false) ON CONFLICT (id) DO NOTHING")


@asynccontextmanager
async def ciclo(app):
    preparar_schema()
    yield


app = FastAPI(title="Estoque da Liga", lifespan=ciclo)


def esta_fora():
    return bool(bd.um("SELECT fora FROM estoque.config WHERE id = 1"))


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/modo")
def modo(fora: bool):
    """Liga/desliga o servico, para os exercicios de resiliencia (etapa 7)."""
    bd.executar("UPDATE estoque.config SET fora = %s WHERE id = 1", (fora,))
    return {"fora": fora}


@app.post("/reservas", status_code=201)
def reservar(r: Reserva):
    if esta_fora():
        raise HTTPException(status_code=503, detail="estoque indisponivel")
    import json
    bd.executar("""INSERT INTO estoque.reserva (pedido_id, itens, status)
                   VALUES (%s, %s, 'reservado')
                   ON CONFLICT (pedido_id) DO UPDATE SET status = 'reservado'""",
                (r.pedido_id, json.dumps([i.model_dump() for i in r.itens])))
    return {"pedido_id": r.pedido_id, "status": "reservado"}


@app.delete("/reservas/{pedido_id}")
def cancelar(pedido_id: str):
    """Compensacao: solta a reserva quando a compra nao fecha."""
    bd.executar("UPDATE estoque.reserva SET status = 'cancelado' WHERE pedido_id = %s", (pedido_id,))
    return {"pedido_id": pedido_id, "status": "cancelado"}


@app.get("/reservas/{pedido_id}")
def ver(pedido_id: str):
    linhas = bd.consulta("SELECT pedido_id, status FROM estoque.reserva WHERE pedido_id = %s", (pedido_id,))
    if not linhas:
        raise HTTPException(status_code=404, detail="sem reserva")
    return linhas[0]

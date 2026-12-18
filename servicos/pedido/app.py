# -*- coding: utf-8 -*-
"""Servico de PEDIDO. Dono do schema 'pedido'. O que orquestra a compra.

Dois caminhos:
  SINCRONO  (POST /pedidos?modo=sync):  chama estoque e pagamento por HTTP, um
            atras do outro. Simples, mas acoplado: se o pagamento cai, o pedido
            cai junto (etapas 1, 2 e, com o disjuntor, 7).
  ASSINCRONO (POST /pedidos?modo=async): grava o pedido e, na MESMA transacao,
            uma linha na OUTBOX; devolve 202 na hora. Um publicador leva a
            outbox para o Kafka, o pagamento cobra quando puder, e um consumidor
            conclui o pedido. Desacoplado (etapas 3, 8).

O disjuntor (circuit breaker) e a tabela pedido.circuito: depois de algumas
falhas seguidas de um servico, o pedido para de chama-lo por um tempo, falha
rapido e nao trava a loja inteira (etapa 7).
"""
import json
import threading
import time
import uuid
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI, HTTPException

from servicos.comum import bd, eventos
from servicos.comum.assinatura import assinar
from servicos.comum.modelos import NovoPedido

import os

TIMEOUT = 2.0
LIMITE_FALHAS = 3
ESPERA_ABERTO = 20          # segundos que o disjuntor fica aberto antes de tentar de novo
_parar = threading.Event()

URLS = {"estoque": os.getenv("ESTOQUE_URL", "http://estoque:8000"),
        "pagamento": os.getenv("PAGAMENTO_URL", "http://pagamento:8000")}
PARCEIRO_URL = os.getenv("PARCEIRO_URL", "http://parceiro:8000")


# -------------------------------------------------------------- schema
def preparar_schema():
    bd.esperar_banco()
    bd.executar("CREATE SCHEMA IF NOT EXISTS pedido")
    bd.executar("""CREATE TABLE IF NOT EXISTS pedido.pedido (
        pedido_id text PRIMARY KEY, status text NOT NULL, valor_total numeric NOT NULL,
        cupom text, cliente_id bigint, itens jsonb NOT NULL, versao int NOT NULL DEFAULT 1,
        criado_em timestamptz NOT NULL DEFAULT now())""")
    # a OUTBOX: o evento nasce na MESMA transacao do pedido. Nunca ha pedido sem evento.
    bd.executar("""CREATE TABLE IF NOT EXISTS pedido.outbox (
        id bigserial PRIMARY KEY, evento_id text NOT NULL, topico text NOT NULL,
        chave text NOT NULL, payload jsonb NOT NULL,
        criado_em timestamptz NOT NULL DEFAULT now(), enviado_em timestamptz)""")
    bd.executar("""CREATE TABLE IF NOT EXISTS pedido.circuito (
        servico text PRIMARY KEY, estado text NOT NULL DEFAULT 'fechado',
        falhas int NOT NULL DEFAULT 0, aberto_em timestamptz,
        ja_abriu boolean NOT NULL DEFAULT false)""")
    for s in URLS:
        bd.executar("INSERT INTO pedido.circuito (servico) VALUES (%s) ON CONFLICT DO NOTHING", (s,))


# -------------------------------------------------------------- disjuntor
class CircuitoAberto(Exception):
    pass


def _circuito(servico):
    return bd.consulta("SELECT estado, falhas, aberto_em FROM pedido.circuito WHERE servico = %s", (servico,))[0]


def _permite(servico):
    c = _circuito(servico)
    if c["estado"] == "aberto":
        import datetime
        aberto = c["aberto_em"]
        if aberto and (datetime.datetime.now(aberto.tzinfo) - aberto).total_seconds() < ESPERA_ABERTO:
            return False
        bd.executar("UPDATE pedido.circuito SET estado = 'meio' WHERE servico = %s", (servico,))
    return True


def _sucesso(servico):
    bd.executar("UPDATE pedido.circuito SET estado = 'fechado', falhas = 0, aberto_em = NULL WHERE servico = %s", (servico,))


def _falha(servico):
    c = _circuito(servico)
    falhas = c["falhas"] + 1
    if falhas >= LIMITE_FALHAS:
        bd.executar("UPDATE pedido.circuito SET estado = 'aberto', falhas = %s, aberto_em = now(), "
                    "ja_abriu = true WHERE servico = %s", (falhas, servico))
    else:
        bd.executar("UPDATE pedido.circuito SET falhas = %s WHERE servico = %s", (falhas, servico))


def chamar(servico, metodo, caminho, **kw):
    """Chamada HTTP com timeout e disjuntor. Se o disjuntor estiver aberto,
    falha RAPIDO, sem nem tentar (etapa 7)."""
    if not _permite(servico):
        raise CircuitoAberto("disjuntor de %s aberto" % servico)
    try:
        r = httpx.request(metodo, URLS[servico] + caminho, timeout=TIMEOUT, **kw)
        r.raise_for_status()
        _sucesso(servico)
        return r
    except (httpx.HTTPError,) as e:
        _falha(servico)
        raise


# -------------------------------------------------------------- parceiro
def notificar_parceiro(pedido_id, valor_total):
    corpo = json.dumps({"pedido_id": pedido_id, "status": "concluido", "valor_total": float(valor_total)})
    try:
        httpx.post(PARCEIRO_URL + "/avisos", content=corpo.encode("utf-8"),
                   headers={"X-Assinatura": assinar(corpo), "Content-Type": "application/json"}, timeout=TIMEOUT)
    except httpx.HTTPError:
        pass


# -------------------------------------------------------------- publicador (outbox -> kafka)
def laco_publicador():
    while not _parar.is_set():
        try:
            pendentes = bd.consulta("SELECT id, evento_id, topico, chave, payload FROM pedido.outbox "
                                    "WHERE enviado_em IS NULL ORDER BY id LIMIT 50")
            for p in pendentes:
                eventos.publicar(p["topico"], p["chave"], p["payload"])
                bd.executar("UPDATE pedido.outbox SET enviado_em = now() WHERE id = %s", (p["id"],))
        except Exception:
            pass
        time.sleep(0.3)


# -------------------------------------------------------------- consumidor (concluidos -> conclui pedido)
def laco_consumidor():
    c = eventos.consumidor("pedido", [eventos.CONCLUIDOS])
    try:
        while not _parar.is_set():
            msg = c.poll(1.0)
            if msg is None or msg.error():
                continue
            dado = eventos.ler(msg)
            pid = dado["pedido_id"]
            linha = bd.consulta("SELECT status, valor_total, cupom, cliente_id, versao FROM pedido.pedido WHERE pedido_id = %s", (pid,))
            if linha and linha[0]["status"] != "concluido":
                p = linha[0]
                con = bd.transacao()
                try:
                    cur = con.cursor()
                    cur.execute("UPDATE pedido.pedido SET status = 'concluido' WHERE pedido_id = %s", (pid,))
                    cur.execute("INSERT INTO pedido.outbox (evento_id, topico, chave, payload) VALUES (%s,%s,%s,%s)",
                                (str(uuid.uuid4()), eventos.PLATAFORMA, pid, json.dumps({
                                    "evento_id": str(uuid.uuid4()), "pedido_id": pid, "status": "concluido",
                                    "valor_total": float(p["valor_total"]), "cupom": p["cupom"],
                                    "cliente_id": p["cliente_id"], "versao": p["versao"]})))
                    con.commit()
                finally:
                    con.close()
                notificar_parceiro(pid, p["valor_total"])
            c.commit(msg)
    finally:
        c.close()


@asynccontextmanager
async def ciclo(app):
    preparar_schema()
    threading.Thread(target=laco_publicador, daemon=True).start()
    threading.Thread(target=laco_consumidor, daemon=True).start()
    yield
    _parar.set()


app = FastAPI(title="Pedido da Liga", lifespan=ciclo)


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/circuito")
def circuito():
    return bd.consulta("SELECT servico, estado, falhas, ja_abriu FROM pedido.circuito ORDER BY servico")


@app.get("/pedidos/{pedido_id}")
def ver(pedido_id: str):
    linhas = bd.consulta("SELECT pedido_id, status, valor_total FROM pedido.pedido WHERE pedido_id = %s", (pedido_id,))
    if not linhas:
        raise HTTPException(status_code=404, detail="sem pedido")
    return linhas[0]


@app.post("/pedidos")
def novo_pedido(p: NovoPedido, modo: str = "async"):
    itens = json.dumps([i.model_dump() for i in p.itens])
    if modo == "sync":
        return _sincrono(p, itens)
    return _assincrono(p, itens)


def _sincrono(p, itens):
    """Chama estoque e pagamento na hora. Se algo falha, compensa (solta a
    reserva) e o pedido inteiro falha: nada fica pela metade (etapas 1, 2, 7)."""
    reservou = False
    try:
        chamar("estoque", "POST", "/reservas", json={"pedido_id": p.pedido_id,
               "itens": [i.model_dump() for i in p.itens]})
        reservou = True
        chamar("pagamento", "POST", "/cobrancas", json={"pedido_id": p.pedido_id, "valor": p.valor_total})
    except (httpx.HTTPError, CircuitoAberto) as e:
        if reservou:
            try:
                httpx.delete(URLS["estoque"] + "/reservas/" + p.pedido_id, timeout=TIMEOUT)
            except httpx.HTTPError:
                pass
        bd.executar("""INSERT INTO pedido.pedido (pedido_id, status, valor_total, cupom, cliente_id, itens, versao)
            VALUES (%s, 'falhou', %s, %s, %s, %s, 1) ON CONFLICT (pedido_id) DO UPDATE SET status = 'falhou'""",
            (p.pedido_id, p.valor_total, p.cupom, p.cliente_id, itens))
        raise HTTPException(status_code=502, detail="a compra falhou: %s" % e)
    bd.executar("""INSERT INTO pedido.pedido (pedido_id, status, valor_total, cupom, cliente_id, itens, versao)
        VALUES (%s, 'concluido', %s, %s, %s, %s, 1) ON CONFLICT (pedido_id) DO UPDATE SET status = 'concluido'""",
        (p.pedido_id, p.valor_total, p.cupom, p.cliente_id, itens))
    notificar_parceiro(p.pedido_id, p.valor_total)
    return {"pedido_id": p.pedido_id, "status": "concluido"}


def _assincrono(p, itens):
    """Grava o pedido 'recebido' e a outbox na MESMA transacao. Devolve 202 na
    hora, mesmo com o pagamento fora do ar (etapas 3, 8)."""
    versao = 2 if p.cupom is not None else 1
    con = bd.transacao()
    try:
        cur = con.cursor()
        cur.execute("""INSERT INTO pedido.pedido (pedido_id, status, valor_total, cupom, cliente_id, itens, versao)
            VALUES (%s, 'recebido', %s, %s, %s, %s, %s) ON CONFLICT (pedido_id) DO NOTHING""",
            (p.pedido_id, p.valor_total, p.cupom, p.cliente_id, itens, versao))
        cur.execute("INSERT INTO pedido.outbox (evento_id, topico, chave, payload) VALUES (%s,%s,%s,%s)",
            (str(uuid.uuid4()), eventos.PAGAMENTOS, p.pedido_id, json.dumps({
                "evento_id": str(uuid.uuid4()), "pedido_id": p.pedido_id,
                "valor": p.valor_total, "versao": versao, "cupom": p.cupom})))
        con.commit()
    finally:
        con.close()
    from fastapi.responses import JSONResponse
    return JSONResponse(status_code=202, content={"pedido_id": p.pedido_id, "status": "recebido"})

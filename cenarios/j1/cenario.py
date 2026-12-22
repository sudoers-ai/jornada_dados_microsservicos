# -*- coding: utf-8 -*-
"""j1: os avisos ao parceiro sao recusados (assinatura errada no reenvio)."""
import uuid

import httpx

from liga.cenarios import Recusa
from liga.nucleo import PARCEIRO
from servicos.comum import bd

VALORES = [120.0, 250.0, 90.0]


def abrir():
    bd.executar("CREATE SCHEMA IF NOT EXISTS chamados")
    bd.executar("DROP TABLE IF EXISTS chamados.avisos_pendentes, chamados.avisos_enviados")
    bd.executar("""CREATE TABLE chamados.avisos_pendentes (
        pedido_id text PRIMARY KEY, valor_total numeric NOT NULL)""")
    lote = uuid.uuid4().hex[:6]
    for i, v in enumerate(VALORES, 1):
        bd.executar("INSERT INTO chamados.avisos_pendentes (pedido_id, valor_total) VALUES (%s, %s)",
                    ("jp-%s-%d" % (lote, i), v))


def desfazer():
    bd.executar("DROP TABLE IF EXISTS chamados.avisos_pendentes, chamados.avisos_enviados")


def conferir(aberto_em):
    r = []
    if bd.um("SELECT to_regclass('chamados.avisos_pendentes') IS NULL"):
        raise Recusa("a tabela chamados.avisos_pendentes sumiu: abra o chamado de novo (make cenario c=j1)")
    pend = bd.consulta("SELECT pedido_id FROM chamados.avisos_pendentes ORDER BY pedido_id")
    if bd.um("SELECT to_regclass('chamados.avisos_enviados') IS NULL"):
        r.append((False, "o script ainda não rodou: rode make rodar f=chamados/j1.py"))
        return r
    enviados = {e["pedido_id"]: e["status_http"] for e in
                bd.consulta("SELECT pedido_id, status_http FROM chamados.avisos_enviados")}
    ruins = [p["pedido_id"] for p in pend if enviados.get(p["pedido_id"]) != 200]
    if ruins:
        r.append((False, "%d de %d avisos ainda sao recusados pelo parceiro (status != 200)" % (len(ruins), len(pend))))
        return r
    r.append((True, "o parceiro aceitou os %d avisos (todos com 200)" % len(pend)))
    # prova de verdade: o parceiro REALMENTE registrou cada aviso
    faltam = []
    for p in pend:
        try:
            rec = httpx.get(PARCEIRO + "/notificacoes/" + p["pedido_id"], timeout=10).json().get("recebidas", 0)
        except httpx.HTTPError:
            rec = 0
        if not rec:
            faltam.append(p["pedido_id"])
    if faltam:
        r.append((False, "o parceiro nao tem registro de %d aviso(s): o 200 nao veio de um envio real" % len(faltam)))
    else:
        r.append((True, "e registrou cada um dos %d avisos" % len(pend)))
    return r

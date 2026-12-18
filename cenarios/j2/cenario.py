# -*- coding: utf-8 -*-
"""j2: a carga de pedidos e recusada pela API com 422 (corpo fora do contrato)."""
import uuid

import httpx

from gerador import extensao_microsservicos as ext
from liga.cenarios import Recusa
from liga.nucleo import PEDIDO
from servicos.comum import bd

# os produtos (SKU) e os clientes da carga vem do catalogo do momento da Liga
_CAT = ext.catalogo_curso()
_CLI = ext.clientes_curso()
QTDS = [1, 2, 3]
VALORES = [130.0, 80.0, 210.0]
LINHAS = [(VALORES[i], _CAT[i]["sku"], QTDS[i], _CLI[i]["id"]) for i in range(3)]


def abrir():
    bd.executar("CREATE SCHEMA IF NOT EXISTS chamados")
    bd.executar("DROP TABLE IF EXISTS chamados.pedidos_entrada, chamados.pedidos_enviados")
    bd.executar("""CREATE TABLE chamados.pedidos_entrada (
        pedido_id text PRIMARY KEY, valor_total numeric NOT NULL, sku text NOT NULL,
        quantidade int NOT NULL, cliente_id bigint NOT NULL)""")
    lote = uuid.uuid4().hex[:6]
    for i, (v, sku, q, cli) in enumerate(LINHAS, 1):
        bd.executar("INSERT INTO chamados.pedidos_entrada (pedido_id, valor_total, sku, quantidade, cliente_id) "
                    "VALUES (%s, %s, %s, %s, %s)", ("jc-%s-%d" % (lote, i), v, sku, q, cli))


def desfazer():
    bd.executar("DROP TABLE IF EXISTS chamados.pedidos_entrada, chamados.pedidos_enviados")


def conferir(aberto_em):
    r = []
    if bd.um("SELECT to_regclass('chamados.pedidos_entrada') IS NULL"):
        raise Recusa("a tabela chamados.pedidos_entrada sumiu: abra o chamado de novo (make cenario c=j2)")
    entrada = bd.consulta("SELECT pedido_id FROM chamados.pedidos_entrada ORDER BY pedido_id")
    if bd.um("SELECT to_regclass('chamados.pedidos_enviados') IS NULL"):
        r.append((False, "o script ainda nao rodou: rode make rodar f=chamados/j2.py"))
        return r
    env = {e["pedido_id"]: e["status_http"] for e in
           bd.consulta("SELECT pedido_id, status_http FROM chamados.pedidos_enviados")}
    ruins = [p["pedido_id"] for p in entrada if env.get(p["pedido_id"]) != 202]
    if ruins:
        r.append((False, "%d de %d pedidos ainda sao recusados pela API (status != 202)" % (len(ruins), len(entrada))))
        return r
    r.append((True, "a API aceitou os %d pedidos (todos com 202)" % len(entrada)))
    faltam = []
    for p in entrada:
        try:
            ok = httpx.get(PEDIDO + "/pedidos/" + p["pedido_id"], timeout=10).status_code == 200
        except httpx.HTTPError:
            ok = False
        if not ok:
            faltam.append(p["pedido_id"])
    if faltam:
        r.append((False, "%d pedido(s) nao aparecem no servico de pedido" % len(faltam)))
    else:
        r.append((True, "e os %d pedidos aparecem no servico de pedido" % len(entrada)))
    return r

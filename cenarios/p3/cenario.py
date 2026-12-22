# -*- coding: utf-8 -*-
"""p3: o consumidor novo quebra com os eventos da versao antiga (sem o campo novo)."""
import json

from liga.cenarios import Recusa
from servicos.comum import bd

# payloads como chegam na fila: a v1 NAO tem 'cupom'; a v2 acrescentou 'cupom'
EVENTOS = [
    {"pedido_id": "pv-1", "valor": 100.0, "versao": 1},
    {"pedido_id": "pv-2", "valor": 250.0, "versao": 2, "cupom": "LIGA10"},
    {"pedido_id": "pv-3", "valor": 90.0, "versao": 1},
    {"pedido_id": "pv-4", "valor": 120.0, "versao": 2, "cupom": "LIGA20"},
]
ESPERADO = 100.0 + 250.0 + 90.0 + 120.0      # 560
COM_CUPOM = {"pv-2": "LIGA10", "pv-4": "LIGA20"}


def abrir():
    bd.executar("CREATE SCHEMA IF NOT EXISTS chamados")
    bd.executar("DROP TABLE IF EXISTS chamados.eventos_versao, chamados.lake_versao")
    bd.executar("""CREATE TABLE chamados.eventos_versao (
        id serial PRIMARY KEY, payload jsonb NOT NULL)""")
    for ev in EVENTOS:
        bd.executar("INSERT INTO chamados.eventos_versao (payload) VALUES (%s)", (json.dumps(ev),))


def desfazer():
    bd.executar("DROP TABLE IF EXISTS chamados.eventos_versao, chamados.lake_versao")


def conferir(aberto_em):
    r = []
    if bd.um("SELECT to_regclass('chamados.eventos_versao') IS NULL"):
        raise Recusa("a tabela chamados.eventos_versao sumiu: abra o chamado de novo (make cenario c=p3)")
    if bd.um("SELECT to_regclass('chamados.lake_versao') IS NULL"):
        r.append((False, "o script ainda não rodou: rode make rodar f=chamados/p3.py"))
        return r
    linhas = bd.consulta("SELECT pedido_id, valor, cupom FROM chamados.lake_versao")
    no_lake = {l["pedido_id"]: l for l in linhas}
    faltam = [ev["pedido_id"] for ev in EVENTOS if ev["pedido_id"] not in no_lake]
    if faltam:
        r.append((False, "%d de %d pedidos nao chegaram ao lake: o consumidor quebra na versao antiga (v1, sem 'cupom')"
                  % (len(faltam), len(EVENTOS))))
        return r
    r.append((True, "os %d pedidos chegaram ao lake (as duas versoes)" % len(EVENTOS)))
    total = float(bd.um("SELECT sum(valor) FROM chamados.lake_versao"))
    if abs(total - ESPERADO) >= 0.001:
        r.append((False, "o total (R$ %.2f) nao bate com o esperado (R$ %.2f)" % (total, ESPERADO)))
        return r
    sem_cupom = [pid for pid, cup in COM_CUPOM.items() if (no_lake[pid]["cupom"] or "") != cup]
    if sem_cupom:
        r.append((False, "o cupom do(s) pedido(s) %s se perdeu: o consumidor novo precisa LER o campo novo (v2)"
                  % ", ".join(sem_cupom)))
    else:
        r.append((True, "e o cupom da v2 foi lido (%d pedido(s))" % len(COM_CUPOM)))
    return r

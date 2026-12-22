# -*- coding: utf-8 -*-
"""s3: evento fora do contrato chegou ao lake; falta a verificacao de contrato."""
import json

from liga.cenarios import Recusa
from servicos.comum import bd

BONS = [
    {"pedido_id": "sc-1", "valor": 100.0, "versao": 1},
    {"pedido_id": "sc-2", "valor": 250.0, "versao": 2, "cupom": "LIGA10"},
    {"pedido_id": "sc-3", "valor": 90.0, "versao": 1},
    {"pedido_id": "sc-4", "valor": 120.0, "versao": 2, "cupom": "LIGA20"},
    {"pedido_id": "sc-5", "valor": 60.0, "versao": 1},
    {"pedido_id": "sc-6", "valor": 75.0, "versao": 2, "cupom": "LIGA5"},
]
RUINS = [
    {"pedido_id": "sc-7", "valor": -50.0, "versao": 1},       # valor negativo
    {"valor": 40.0, "versao": 1},                             # sem pedido_id
    {"pedido_id": "sc-9", "valor": 80.0, "versao": 99},       # versao fora do contrato
    {"pedido_id": "sc-10", "valor": None, "versao": 2, "cupom": "X"},   # valor nulo
]
ESPERADO = sum(e["valor"] for e in BONS)       # 695
IDS_BONS = {e["pedido_id"] for e in BONS}


def abrir():
    bd.executar("CREATE SCHEMA IF NOT EXISTS chamados")
    bd.executar("DROP TABLE IF EXISTS chamados.eventos_contrato, chamados.lake_contrato, chamados.quarentena_contrato")
    bd.executar("""CREATE TABLE chamados.eventos_contrato (
        id serial PRIMARY KEY, payload jsonb NOT NULL)""")
    for ev in BONS + RUINS:
        bd.executar("INSERT INTO chamados.eventos_contrato (payload) VALUES (%s)", (json.dumps(ev),))


def desfazer():
    bd.executar("DROP TABLE IF EXISTS chamados.eventos_contrato, chamados.lake_contrato, chamados.quarentena_contrato")


def conferir(aberto_em):
    r = []
    if bd.um("SELECT to_regclass('chamados.eventos_contrato') IS NULL"):
        raise Recusa("a tabela chamados.eventos_contrato sumiu: abra o chamado de novo (make cenario c=s3)")
    total_eventos = bd.um("SELECT count(*) FROM chamados.eventos_contrato")
    if bd.um("SELECT to_regclass('chamados.lake_contrato') IS NULL"):
        r.append((False, "o script ainda não rodou: rode make rodar f=chamados/s3.py"))
        return r
    no_lake = [l["pedido_id"] for l in bd.consulta("SELECT pedido_id FROM chamados.lake_contrato")]
    extras = [p for p in no_lake if p not in IDS_BONS]
    if None in no_lake or extras:
        r.append((False, "evento fora do contrato passou para o lake (%d): a verificacao deixou entrar dado invalido"
                  % (len([p for p in no_lake if p is None or p in extras]))))
        return r
    faltam = [p for p in IDS_BONS if p not in no_lake]
    if faltam:
        r.append((False, "%d evento(s) bom(ns) nao chegaram ao lake: a verificacao barrou dado valido" % len(faltam)))
        return r
    total = float(bd.um("SELECT sum(valor) FROM chamados.lake_contrato"))
    if abs(total - ESPERADO) >= 0.001:
        r.append((False, "o total no lake (R$ %.2f) nao bate com o esperado (R$ %.2f)" % (total, ESPERADO)))
        return r
    r.append((True, "o lake tem so os %d eventos bons: R$ %.2f" % (len(IDS_BONS), ESPERADO)))
    if bd.um("SELECT to_regclass('chamados.quarentena_contrato') IS NULL"):
        r.append((False, "falta a quarentena: os eventos fora do contrato precisam ficar guardados com o motivo"))
        return r
    em_quarentena = bd.um("SELECT count(*) FROM chamados.quarentena_contrato")
    com_motivo = bd.um("SELECT count(*) FROM chamados.quarentena_contrato WHERE motivo IS NOT NULL AND motivo <> ''")
    if em_quarentena != len(RUINS) or com_motivo != len(RUINS):
        r.append((False, "a quarentena tem %d evento(s) com motivo, e o esperado e %d fora do contrato"
                  % (com_motivo, len(RUINS))))
        return r
    r.append((True, "e os %d eventos fora do contrato ficaram na quarentena, com motivo" % len(RUINS)))
    if len(no_lake) + em_quarentena != total_eventos:
        r.append((False, "a conta nao fecha: lake + quarentena nao soma os %d eventos que entraram" % total_eventos))
    else:
        r.append((True, "nada se perdeu: lake + quarentena = os %d eventos que entraram" % total_eventos))
    return r

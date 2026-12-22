# -*- coding: utf-8 -*-
"""p1: a fila entope na mensagem ruim; falta uma fila morta (dead-letter)."""
import httpx

from liga.cenarios import Recusa
from liga.nucleo import PARCEIRO
from servicos.comum import bd

# (ordem, valor_total)  -> None e a mensagem ruim que entope a fila
FILA = [(1, 120.0), (2, 250.0), (3, None), (4, 90.0), (5, 60.0)]


def abrir():
    bd.executar("CREATE SCHEMA IF NOT EXISTS chamados")
    bd.executar("DROP TABLE IF EXISTS chamados.fila_avisos, chamados.avisos_saida, chamados.fila_morta")
    bd.executar("""CREATE TABLE chamados.fila_avisos (
        pedido_id text PRIMARY KEY, ordem int NOT NULL, valor_total numeric)""")
    import uuid
    lote = uuid.uuid4().hex[:6]
    for ordem, valor in FILA:
        bd.executar("INSERT INTO chamados.fila_avisos (pedido_id, ordem, valor_total) VALUES (%s, %s, %s)",
                    ("pf-%s-%d" % (lote, ordem), ordem, valor))


def desfazer():
    bd.executar("DROP TABLE IF EXISTS chamados.fila_avisos, chamados.avisos_saida, chamados.fila_morta")


def conferir(aberto_em):
    r = []
    if bd.um("SELECT to_regclass('chamados.fila_avisos') IS NULL"):
        raise Recusa("a tabela chamados.fila_avisos sumiu: abra o chamado de novo (make cenario c=p1)")
    bons = bd.consulta("SELECT pedido_id FROM chamados.fila_avisos WHERE valor_total IS NOT NULL ORDER BY ordem")
    ruins = bd.consulta("SELECT pedido_id FROM chamados.fila_avisos WHERE valor_total IS NULL")
    if bd.um("SELECT to_regclass('chamados.avisos_saida') IS NULL"):
        r.append((False, "o script ainda não rodou: rode make rodar f=chamados/p1.py"))
        return r
    saida = {e["pedido_id"]: e["status_http"] for e in
             bd.consulta("SELECT pedido_id, status_http FROM chamados.avisos_saida")}
    parados = [b["pedido_id"] for b in bons if saida.get(b["pedido_id"]) != 200]
    if parados:
        r.append((False, "%d de %d avisos bons ainda não saíram: a fila entupiu na mensagem ruim"
                  % (len(parados), len(bons))))
        return r
    r.append((True, "os %d avisos bons saíram (todos com 200)" % len(bons)))
    faltam = []
    for b in bons:
        try:
            rec = httpx.get(PARCEIRO + "/notificacoes/" + b["pedido_id"], timeout=10).json().get("recebidas", 0)
        except httpx.HTTPError:
            rec = 0
        if not rec:
            faltam.append(b["pedido_id"])
    if faltam:
        r.append((False, "o parceiro nao tem registro de %d aviso(s): o 200 nao veio de um envio real" % len(faltam)))
        return r
    r.append((True, "e o parceiro registrou cada um"))
    if bd.um("SELECT to_regclass('chamados.fila_morta') IS NULL"):
        guardados = []
    else:
        guardados = [m["pedido_id"] for m in bd.consulta("SELECT pedido_id FROM chamados.fila_morta")]
    perdidas = [x["pedido_id"] for x in ruins if x["pedido_id"] not in guardados]
    if perdidas:
        r.append((False, "a mensagem ruim se perdeu: ela precisa ir para uma fila morta, nao sumir em silencio"))
    else:
        r.append((True, "e a mensagem ruim ficou guardada na fila morta (%d)" % len(ruins)))
    return r

# -*- coding: utf-8 -*-
"""s1: pedidos que nao chegaram ao lake (publicacao fora da transacao: outbox)."""
from liga.cenarios import Recusa
from servicos.comum import bd

# a fonte da verdade: todo pedido TEM de chegar ao lake, uma vez
PEDIDOS = [("so-1", 100.0), ("so-2", 250.0), ("so-3", 90.0), ("so-4", 120.0), ("so-5", 60.0)]
ESPERADO = sum(v for _, v in PEDIDOS)        # 620


def abrir():
    bd.executar("CREATE SCHEMA IF NOT EXISTS chamados")
    bd.executar("DROP TABLE IF EXISTS chamados.pedidos_fonte, chamados.outbox_evento, chamados.lake_entregue")
    bd.executar("""CREATE TABLE chamados.pedidos_fonte (
        pedido_id text PRIMARY KEY, valor numeric NOT NULL)""")
    bd.executar("""CREATE TABLE chamados.outbox_evento (
        id bigserial PRIMARY KEY, evento_id text NOT NULL, pedido_id text NOT NULL,
        valor numeric NOT NULL, enviado_em timestamptz)""")
    bd.executar("""CREATE TABLE chamados.lake_entregue (
        pedido_id text NOT NULL, valor numeric NOT NULL, evento_id text)""")
    for pid, valor in PEDIDOS:
        bd.executar("INSERT INTO chamados.pedidos_fonte (pedido_id, valor) VALUES (%s, %s)", (pid, valor))
    # a outbox NAO foi gravada na mesma transacao do pedido: faltam eventos de
    # so-3 e so-5 (perdidos na origem) e ha um evento DUPLICADO de so-1.
    eventos = [("e-1", "so-1", 100.0), ("e-1", "so-1", 100.0),     # duplicado (mesmo evento_id)
               ("e-2", "so-2", 250.0), ("e-4", "so-4", 120.0)]
    for ev, pid, valor in eventos:
        bd.executar("INSERT INTO chamados.outbox_evento (evento_id, pedido_id, valor) VALUES (%s, %s, %s)",
                    (ev, pid, valor))


def desfazer():
    bd.executar("DROP TABLE IF EXISTS chamados.pedidos_fonte, chamados.outbox_evento, chamados.lake_entregue")


def conferir(aberto_em):
    r = []
    if bd.um("SELECT to_regclass('chamados.pedidos_fonte') IS NULL"):
        raise Recusa("a tabela chamados.pedidos_fonte sumiu: abra o chamado de novo (make cenario c=s1)")
    fonte = {p["pedido_id"]: float(p["valor"]) for p in
             bd.consulta("SELECT pedido_id, valor FROM chamados.pedidos_fonte")}
    if bd.um("SELECT to_regclass('chamados.lake_entregue') IS NULL"):
        r.append((False, "o script ainda nao rodou: rode make rodar f=chamados/s1.py"))
        return r
    por_pedido = {l["pedido_id"]: l["n"] for l in bd.consulta(
        "SELECT pedido_id, count(*) AS n FROM chamados.lake_entregue GROUP BY pedido_id")}
    faltam = [p for p in fonte if p not in por_pedido]
    if faltam:
        r.append((False, "%d de %d pedidos nao chegaram ao lake: o evento se perdeu na origem (faltou a outbox)"
                  % (len(faltam), len(fonte))))
        return r
    dup = [p for p, n in por_pedido.items() if n > 1]
    if dup:
        r.append((False, "%d pedido(s) aparecem mais de uma vez no lake: a entrega repetiu (falta idempotencia)" % len(dup)))
        return r
    r.append((True, "os %d pedidos chegaram ao lake, uma vez cada" % len(fonte)))
    total = float(bd.um("SELECT sum(valor) FROM chamados.lake_entregue"))
    if abs(total - ESPERADO) >= 0.001:
        r.append((False, "o total no lake (R$ %.2f) nao bate com a fonte (R$ %.2f)" % (total, ESPERADO)))
        return r
    r.append((True, "e o total bate: R$ %.2f" % ESPERADO))
    sem_evento = bd.um("""SELECT count(*) FROM chamados.pedidos_fonte p
        WHERE NOT EXISTS (SELECT 1 FROM chamados.outbox_evento o
                          WHERE o.pedido_id = p.pedido_id AND o.enviado_em IS NOT NULL)""")
    if sem_evento:
        r.append((False, "%d pedido(s) nao tem um evento entregue na outbox: a reconciliacao nao fechou" % sem_evento))
    else:
        r.append((True, "cada pedido tem um evento marcado como entregue na outbox"))
    return r

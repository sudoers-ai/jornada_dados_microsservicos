# -*- coding: utf-8 -*-
"""s2: o lote martela o estoque que ja caiu; falta um disjuntor (circuit breaker)."""
from liga.cenarios import Recusa
from servicos.comum import bd

LOTE = [("sr-1", "LIVRO", 1), ("sr-2", "CANECA", 2), ("sr-3", "CAMISETA", 1),
        ("sr-4", "CADERNO", 3), ("sr-5", "CANETA", 5), ("sr-6", "ADESIVO", 2),
        ("sr-7", "BONE", 1), ("sr-8", "MOCHILA", 1)]
LIMITE_CHAMADAS = 3        # com o disjuntor, poucas chamadas bastam para desistir


def _estoque_fora(valor):
    if not bd.um("SELECT to_regclass('estoque.config') IS NULL"):
        bd.executar("INSERT INTO estoque.config (id, fora) VALUES (1, %s) "
                    "ON CONFLICT (id) DO UPDATE SET fora = EXCLUDED.fora", (valor,))


def abrir():
    bd.executar("CREATE SCHEMA IF NOT EXISTS chamados")
    _estoque_fora(True)           # o estoque esta fora do ar: o lote vai cair nele
    bd.executar("DROP TABLE IF EXISTS chamados.lote_reservas, chamados.lote_resultado, chamados.lote_metrica")
    bd.executar("""CREATE TABLE chamados.lote_reservas (
        pedido_id text PRIMARY KEY, sku text NOT NULL, quantidade int NOT NULL)""")
    for pid, sku, q in LOTE:
        bd.executar("INSERT INTO chamados.lote_reservas (pedido_id, sku, quantidade) VALUES (%s, %s, %s)",
                    (pid, sku, q))


def desfazer():
    _estoque_fora(False)          # religa o estoque: o chamado nao deixa ninguem fora do ar
    bd.executar("DROP TABLE IF EXISTS chamados.lote_reservas, chamados.lote_resultado, chamados.lote_metrica")


def conferir(aberto_em):
    r = []
    if bd.um("SELECT to_regclass('chamados.lote_reservas') IS NULL"):
        raise Recusa("a tabela chamados.lote_reservas sumiu: abra o chamado de novo (make cenario c=s2)")
    total = bd.um("SELECT count(*) FROM chamados.lote_reservas")
    if bd.um("SELECT to_regclass('chamados.lote_resultado') IS NULL"):
        r.append((False, "o script ainda nao rodou: rode make rodar f=chamados/s2.py"))
        return r
    processados = bd.um("SELECT count(*) FROM chamados.lote_resultado")
    if processados != total:
        r.append((False, "%d de %d itens do lote ficaram sem resposta: algum se perdeu" % (total - processados, total)))
        return r
    r.append((True, "os %d itens do lote ficaram registrados (nenhum perdido)" % total))
    if bd.um("SELECT to_regclass('chamados.lote_metrica') IS NULL"):
        r.append((False, "falta chamados.lote_metrica: registre quantas chamadas o lote fez ao estoque"))
        return r
    chamadas = bd.um("SELECT chamadas FROM chamados.lote_metrica LIMIT 1")
    if chamadas is None:
        r.append((False, "chamados.lote_metrica esta vazia: registre as chamadas ao estoque"))
        return r
    if chamadas > LIMITE_CHAMADAS:
        r.append((False, "o lote chamou o estoque %d vezes com ele fora do ar: sem disjuntor, martela o servico "
                  "(esperado ate %d)" % (chamadas, LIMITE_CHAMADAS)))
        return r
    r.append((True, "o disjuntor segurou: %d chamada(s) ao estoque, e desistiu rapido" % chamadas))
    return r

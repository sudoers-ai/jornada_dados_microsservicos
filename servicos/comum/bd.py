# -*- coding: utf-8 -*-
"""Conexao com o PostgreSQL. Cada servico e dono do SEU schema.

Nao ha DDL compartilhada: cada servico cria o seu schema e as suas tabelas
ao subir (preparar_schema). E o contrato de dados em codigo: o pagamento nao
enxerga a tabela do estoque, e vice-versa.
"""
import os
import time

import psycopg2
import psycopg2.extras

_CFG = dict(
    host=os.getenv("PGHOST", "postgres"),
    dbname=os.getenv("PGDATABASE", "liga"),
    user=os.getenv("PGUSER", "sudoers"),
    password=os.getenv("PGPASSWORD", "password"),
)


def conexao():
    con = psycopg2.connect(**_CFG)
    con.autocommit = True
    return con


def esperar_banco(tentativas=30):
    for _ in range(tentativas):
        try:
            conexao().close()
            return
        except psycopg2.Error:
            time.sleep(1)
    raise RuntimeError("o banco nao respondeu")


def executar(sql, args=None):
    con = conexao()
    try:
        cur = con.cursor()
        cur.execute(sql, args)
    finally:
        con.close()


def consulta(sql, args=None):
    con = conexao()
    try:
        cur = con.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cur.execute(sql, args)
        return [dict(r) for r in cur.fetchall()]
    finally:
        con.close()


def um(sql, args=None):
    con = conexao()
    try:
        cur = con.cursor()
        cur.execute(sql, args)
        linha = cur.fetchone()
        return linha[0] if linha else None
    finally:
        con.close()


def transacao():
    """Uma conexao SEM autocommit, para gravar duas tabelas de uma vez
    (o padrao outbox: a mudanca de negocio e o evento, juntos)."""
    con = psycopg2.connect(**_CFG)
    con.autocommit = False
    return con

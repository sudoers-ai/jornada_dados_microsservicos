# -*- coding: utf-8 -*-
"""
Chamado s3: levar os eventos da fila para o lake, com verificacao de contrato.

Le chamados.eventos_contrato (payloads). Rode:

    make rodar f=chamados/s3.py
"""
from servicos.comum import bd

bd.executar("DROP TABLE IF EXISTS chamados.lake_contrato")
bd.executar("""CREATE TABLE chamados.lake_contrato (
    pedido_id text, valor numeric, versao int, cupom text)""")
bd.executar("DROP TABLE IF EXISTS chamados.quarentena_contrato")
bd.executar("CREATE TABLE chamados.quarentena_contrato (payload jsonb NOT NULL, motivo text)")

eventos = bd.consulta("SELECT payload FROM chamados.eventos_contrato ORDER BY id")
for e in eventos:
    d = e["payload"]
    # BUG: nenhuma verificacao de contrato. Todo evento vai direto para o lake,
    # inclusive os que estao fora do contrato (valor negativo, sem pedido_id,
    # versao desconhecida). O dado ruim contamina o relatorio.
    bd.executar("INSERT INTO chamados.lake_contrato (pedido_id, valor, versao, cupom) VALUES (%s, %s, %s, %s)",
                (d.get("pedido_id"), d.get("valor"), d.get("versao"), d.get("cupom")))
print("Eventos gravados no lake (sem conferir): %d" % len(eventos))

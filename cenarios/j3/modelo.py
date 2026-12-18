# -*- coding: utf-8 -*-
"""
Chamado j3: faturamento a partir dos eventos de item.

Le chamados.eventos_itens e grava o faturamento total em chamados.faturamento.
Rode:

    make rodar f=chamados/j3.py
"""
from servicos.comum import bd

bd.executar("DROP TABLE IF EXISTS chamados.faturamento")
bd.executar("CREATE TABLE chamados.faturamento (total numeric NOT NULL)")

# BUG: ha um evento por ITEM, e cada evento repete o valor_total do pedido
# inteiro. Somar todas as linhas conta o mesmo pedido varias vezes.
total = bd.um("SELECT sum(valor_total) FROM chamados.eventos_itens")

bd.executar("INSERT INTO chamados.faturamento (total) VALUES (%s)", (total,))
print("Faturamento gravado: R$ %.2f" % float(total))

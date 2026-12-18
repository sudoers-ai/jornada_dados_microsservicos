**Dica 3: como resolver.** Reduza ao grão de pedido antes de somar. Por exemplo:
`SELECT sum(valor_total) FROM (SELECT DISTINCT pedido_id, valor_total FROM
chamados.eventos_itens) AS p`. Rode de novo e confira.

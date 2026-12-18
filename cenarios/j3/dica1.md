**Dica 1: onde olhar.** Olhe a tabela: `SELECT pedido_id, count(*), min(valor_total)
FROM chamados.eventos_itens GROUP BY pedido_id;`. O mesmo pedido aparece em
várias linhas, e **todas** repetem o valor do pedido inteiro.

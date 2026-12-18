**Dica 1: onde olhar.** Compare as três tabelas:
`SELECT pedido_id FROM chamados.pedidos_fonte EXCEPT SELECT pedido_id FROM chamados.outbox_evento;`
mostra os pedidos **sem evento** (perdidos na origem). E
`SELECT evento_id, count(*) FROM chamados.outbox_evento GROUP BY evento_id;`
mostra o evento **duplicado**.

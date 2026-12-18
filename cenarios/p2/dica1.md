**Dica 1: onde olhar.** Veja a tabela:
`SELECT evento_id, pedido_id, tentativa FROM chamados.pagamentos_evento ORDER BY evento_id;`.
O mesmo `evento_id` aparece em mais de uma linha (a retentativa), e o script
cobra uma vez por **linha**.

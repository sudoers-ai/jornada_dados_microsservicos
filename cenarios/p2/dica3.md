**Dica 3: como resolver.** Deduplique pelo `evento_id`, ignorando a `tentativa`.
Por exemplo: `SELECT DISTINCT evento_id, pedido_id, valor FROM chamados.pagamentos_evento`
(ou guarde os `evento_id` já processados e pule os repetidos). Grave uma linha
por pedido em `chamados.cobrancas_dedup` e some. Rode de novo e confira.

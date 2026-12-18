**Dica 1: onde olhar.** Olhe os payloads:
`SELECT payload FROM chamados.eventos_contrato;`. A maioria está no contrato,
mas alguns não: valor negativo, falta de `pedido_id`, uma `versao` que não
existe, valor nulo. O `chamados/s3.py` de hoje grava **todos** no lake.

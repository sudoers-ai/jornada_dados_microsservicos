**Dica 3: como resolver.** Leia o campo com `payload.get("cupom")`: vem `None`
na v1 e o valor na v2. Grave `pedido_id`, `valor` e `cupom` (nulo quando não
houver) em `chamados.lake_versao`. Não descarte o cupom da v2 — ele é o campo
novo que você precisa ler. Rode de novo e confira.

**Dica 2: o que está errado.** O campo `itens` vai como lista **vazia** (`[]`).
O contrato exige pelo menos um item (`min_length=1`): um pedido sem item não é
um pedido. Os dados do item (`sku` e `quantidade`) estão na tabela de entrada.

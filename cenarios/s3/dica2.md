**Dica 2: o que está errado.** Não há verificação de contrato. O contrato do
evento (como o OpenAPI dos serviços) exige: `pedido_id` presente, `valor`
numérico **maior que zero**, `versao` entre as conhecidas (1 ou 2). Validar só
um campo (por exemplo, só o `pedido_id`) ainda deixa passar o valor negativo
e a versão desconhecida.

**Dica 3: como resolver.** Para cada evento, cheque todas as regras do contrato.
Se passar, grave em `chamados.lake_contrato` (`pedido_id`, `valor`, `versao`,
`cupom`). Se não passar, grave em `chamados.quarentena_contrato` (`payload` e
`motivo`, dizendo qual regra falhou). Assim lake + quarentena somam todos os
eventos que entraram. Rode de novo e confira.

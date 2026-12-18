**Dica 2: o que está errado.** A mensagem ruim (`valor_total` nulo) estoura em
`float(None)`, e como o `try` envolve o laço todo, o envio para ali: as
mensagens seguintes **nunca saem**. É o "head-of-line blocking": uma mensagem
presa segura a fila inteira.

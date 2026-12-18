# O consumidor novo parou de ler os pedidos antigos

**De:** Mariana, da Plataforma de Dados

> A Liga acrescentou o campo `cupom` ao evento de pedido (é a **versão 2**).
> Eu atualizei o meu consumidor (`chamados/p3.py`) para ler o cupom, mas agora
> ele **quebra** nos eventos antigos (**versão 1**, que não têm `cupom`), e
> esses pedidos pararam de chegar ao lake (`chamados.lake_versao`). Na fila
> andam as duas versões ao mesmo tempo. Preciso ler as duas: as antigas sem
> cupom e as novas com cupom.

**Está resolvido quando:** todos os pedidos chegam ao lake (as duas versões),
o total bate, e o cupom da versão 2 é gravado (nulo na versão 1).

## Como resolver

1. Rode e veja onde quebra: `make rodar f=chamados/p3.py`
2. Corrija o `chamados/p3.py` e rode de novo.
3. Confira: `make conferir c=p3`

Um campo novo e **opcional** mantém a compatibilidade: o consumidor tem de
tolerar o evento antigo (sem o campo) e também ler o campo novo quando ele vem.

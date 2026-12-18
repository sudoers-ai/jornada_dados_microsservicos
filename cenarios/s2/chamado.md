# O lote martela o estoque que já caiu

**De:** Pedro, do plantão (SRE)

> O estoque caiu de madrugada, e o lote de reservas (`chamados.lote_reservas`)
> ficou **batendo nele sem parar** — cada item tentado várias vezes, horas a fio,
> enchendo o log e atrasando o serviço quando ele voltou. O script é o
> `chamados/s2.py`. Com um serviço claramente fora do ar, o lote tem de
> **desistir rápido** em vez de insistir, e não pode **perder** nenhum item:
> os que não deram, ficam marcados como "falhou" para a gente reprocessar depois.

**Está resolvido quando:** todos os itens do lote ficam registrados (nenhum
perdido) e o lote faz poucas chamadas ao estoque — o disjuntor abre e para de
insistir.

## Como resolver

1. Rode e veja quantas chamadas faz: `make rodar f=chamados/s2.py`
2. Escreva o disjuntor no `chamados/s2.py` e rode de novo.
3. Confira: `make conferir c=s2`

É o **circuit breaker** (etapa 7): depois de algumas falhas seguidas de um
serviço, pare de chamá-lo por um tempo e **falhe rápido**, sem derrubar o lote
nem martelar quem já está no chão.

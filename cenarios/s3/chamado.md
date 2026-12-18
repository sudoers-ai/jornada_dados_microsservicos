# Dado fora do contrato chegou até o relatório

**De:** Gabriela, de Governança

> O relatório da diretoria saiu com número errado, e a origem foi um **evento
> fora do contrato** que entrou no lake: um pedido com valor negativo, outro
> sem `pedido_id`, outro com uma versão que não existe. Hoje a integração grava
> no lake **tudo** que chega da fila (`chamados.eventos_contrato`), sem conferir
> nada. Escreve o `chamados/s3.py` que valida o contrato do evento **antes** do
> lake: o que está certo entra em `chamados.lake_contrato`; o que está errado
> vai para a **quarentena** (`chamados.quarentena_contrato`) com o motivo —
> nada se perde, mas nada ruim passa.

**Está resolvido quando:** o lake tem só os eventos válidos (o total bate), os
inválidos ficam na quarentena com o motivo, e lake + quarentena somam tudo que
entrou.

## Como resolver

1. Rode e veja o que entra hoje: `make rodar f=chamados/s3.py`
2. Escreva a verificação de contrato no `chamados/s3.py` e rode de novo.
3. Confira: `make conferir c=s3`

É o **gate de qualidade** na fronteira entre o serviço e a plataforma: o
contrato do evento (campos obrigatórios, tipos e faixas) vira uma verificação,
e o dado que não respeita o contrato não contamina o lake.

<!-- videos:inicio -->
## 💡 Dica de apoio (grátis)

Esta dica é grátis: o material explica o conceito por trás do chamado, não a resposta.

- [Contrato de Dados  Evite Problemas e Colabore Melhor](https://www.youtube.com/shorts/34VocKcma38) — corte rápido
<!-- videos:fim -->

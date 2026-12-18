# A API de pedidos recusa a nossa carga

**De:** Mariana, da Plataforma de Dados

> Estou subindo para a API de pedidos uma leva de compras que veio de um sistema
> legado (tabela `chamados.pedidos_entrada`). O meu script `chamados/j2.py`
> manda tudo para `POST /pedidos`, mas **a API devolve `422`** em todos e não
> aceita nenhum. O valor e os itens estão na tabela. O que o contrato está
> esperando que eu não estou mandando?

**Está resolvido quando:** a API aceita os três pedidos (todos com `202`) e eles
aparecem no serviço de pedido.

## Como resolver

1. Rode e leia o erro: `make rodar f=chamados/j2.py`
2. Corrija o `chamados/j2.py` e rode de novo.
3. Confira: `make conferir c=j2`

O `422` é o contrato (OpenAPI) da API te avisando, ANTES de tocar no banco, que
o corpo do pedido não está no formato combinado.

<!-- videos:inicio -->
## 💡 Dica de apoio (grátis)

Esta dica é grátis: o material explica o conceito por trás do chamado, não a resposta.

- [Contrato de Dados  Evite Problemas e Colabore Melhor](https://www.youtube.com/shorts/34VocKcma38) — corte rápido
<!-- videos:fim -->

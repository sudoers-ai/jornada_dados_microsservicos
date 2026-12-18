# O mesmo pedido foi cobrado duas vezes

**De:** Rafaela, da Controladoria

> O relatório de cobranças veio **maior do que a venda real**. A fila de
> pagamentos entrega "pelo menos uma vez" (`at-least-once`): quando há uma
> retentativa, o **mesmo evento chega repetido** — mesmo `evento_id`, só muda
> o número da tentativa (tabela `chamados.pagamentos_evento`). O meu script
> `chamados/p2.py` soma tudo e cobra o pedido de novo a cada retentativa.
> Preciso que cada pedido seja cobrado **uma vez só**.

**Está resolvido quando:** há uma cobrança por pedido em `chamados.cobrancas_dedup`
e o total em `chamados.cobranca_total` é a soma de cada pedido contada uma vez.

## Como resolver

1. Rode e veja o número: `make rodar f=chamados/p2.py`
2. Corrija o `chamados/p2.py` e rode de novo.
3. Confira: `make conferir c=p2`

Numa fila "pelo menos uma vez", o consumidor precisa ser **idempotente**:
processar o mesmo evento duas vezes tem de dar o mesmo resultado que uma.

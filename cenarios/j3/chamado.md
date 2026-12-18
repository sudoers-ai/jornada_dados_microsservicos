# O faturamento da plataforma não bate com o financeiro

**De:** Bianca, de Dados & BI

> A plataforma recebe **um evento por item** do pedido (foi assim que a
> integração nasceu). Montei um relatório de faturamento a partir desses eventos,
> na tabela `chamados.eventos_itens`, mas o número deu **muito acima** do que o
> financeiro fechou. O script é o `chamados/j3.py`. O total que ele grava em
> `chamados.faturamento` está inflado. Onde está a conta errada?

**Está resolvido quando:** o total em `chamados.faturamento` é o faturamento de
verdade: a soma do valor de cada pedido contada **uma vez**.

## Como resolver

1. Rode e veja o número: `make rodar f=chamados/j3.py`
2. Corrija o `chamados/j3.py` e rode de novo.
3. Confira: `make conferir c=j3`

Cada linha de `chamados.eventos_itens` repete o `valor_total` do pedido inteiro,
uma vez por item. Some com cuidado.

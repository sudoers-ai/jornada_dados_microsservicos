# Alguns pedidos nunca chegaram ao lake

**De:** Mariana, da Plataforma de Dados

> O faturamento no lake está **abaixo** do transacional, e descobri por quê:
> alguns pedidos foram gravados, mas o evento para a plataforma **nunca saiu**
> — a publicação não estava na mesma transação do pedido, e quando o serviço
> reiniciou, o evento se perdeu. A fonte da verdade é `chamados.pedidos_fonte`;
> o que já saiu está em `chamados.outbox_evento` (com um evento duplicado, de
> uma publicação repetida); o lake é `chamados.lake_entregue`. Escreve o
> `chamados/s1.py` que **reconcilia**: todo pedido tem de chegar ao lake, uma
> vez só — nem a menos, nem a mais.

**Está resolvido quando:** todo pedido da fonte aparece no lake exatamente uma
vez, o total bate, e cada pedido tem um evento marcado como entregue na outbox.

## Como resolver

1. Rode e veja o estado: `make rodar f=chamados/s1.py`
2. Escreva a reconciliação no `chamados/s1.py` e rode de novo.
3. Confira: `make conferir c=s1`

É o padrão **outbox**: o evento deveria nascer na mesma transação do pedido.
Como alguns se perderam, a reconciliação cria o que falta e entrega tudo de
forma **idempotente** — rodar duas vezes não pode duplicar nada.

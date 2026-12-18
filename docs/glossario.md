# 📖 Glossário

> ⬅️ [README principal](../README.md)

**Microsserviço** — um serviço pequeno, dono do seu dado, que conversa com os
outros só por contrato (API ou evento).

**Síncrono** — o chamador espera a resposta na hora. Simples, mas acoplado: se o
chamado cai, o chamador cai junto.

**Assíncrono** — o chamador deixa um recado (um evento numa fila) e segue. O
outro processa quando puder.

**Contrato / OpenAPI** — o combinado de uma API: o que entra, o que sai, o que é
recusado. O `422` é o contrato recusando um corpo fora do formato.

**Evento** — um fato que aconteceu ("pedido recebido"), publicado numa fila
(Kafka) para quem interessar consumir.

**Webhook** — uma chamada HTTP que avisa um sistema externo. Assinado (HMAC)
para o destino confiar que veio de quem diz.

**Idempotência** — processar o mesmo evento duas vezes tem o mesmo efeito de
processar uma. A defesa contra a entrega repetida da fila.

**Compatibilidade para trás** — uma versão nova do evento que não quebra quem lê
a antiga (um campo novo entra como opcional).

**Registro de esquemas** — onde ficam as versões de um evento e a regra de quais
são compatíveis.

**Timeout / retentativa / disjuntor (circuit breaker)** — as defesas de
resiliência: não esperar demais, tentar de novo com cuidado e, depois de muitas
falhas, parar de chamar e falhar rápido.

**Outbox** — o padrão que grava, na mesma transação, a mudança de negócio e o
evento a publicar. Garante que nenhum pedido gravado fique sem evento.

**Saga / compensação** — quando um passo falha, desfaz os passos anteriores (a
reserva do estoque é solta).

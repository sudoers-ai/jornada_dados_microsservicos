**Dica 3: como resolver.** Em dois passos: (1) para cada pedido da fonte **sem**
evento na outbox, insira um evento novo (um `evento_id` novo, p.ex. `uuid4().hex`);
(2) entregue a outbox ao lake deduplicando pelo `evento_id` (pule os que já
entraram) e marque `enviado_em`. Assim rodar de novo não duplica nada. Rode e confira.

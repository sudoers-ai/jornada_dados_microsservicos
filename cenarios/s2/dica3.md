**Dica 3: como resolver.** Conte as falhas seguidas. Depois de 3, **abra o
disjuntor**: pare de chamar o estoque e marque o resto do lote como "falhou"
sem nem tentar. Grave o resultado de cada item em `chamados.lote_resultado`
(`pedido_id`, `status`) e o total de chamadas em `chamados.lote_metrica`
(`chamadas`). Use um `timeout` curto em cada chamada. Rode de novo e confira.

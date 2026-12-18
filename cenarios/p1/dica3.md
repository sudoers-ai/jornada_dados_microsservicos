**Dica 3: como resolver.** Isole cada mensagem: coloque o `try/except` **dentro**
do laço, por mensagem. Quando uma falhar, grave-a em `chamados.fila_morta`
(crie a tabela: `pedido_id` e `motivo`) e siga para a próxima. Assim as boas
saem e a ruim fica guardada, não perdida. Rode de novo e confira.

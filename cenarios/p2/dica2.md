**Dica 2: o que está errado.** O `evento_id` é a **chave de idempotência**: duas
linhas com o mesmo `evento_id` são a mesma cobrança, repetida. Cuidado com o
atalho `SELECT DISTINCT *`: como a coluna `tentativa` é diferente, ele **não**
junta as retentativas — e o total continua inflado.

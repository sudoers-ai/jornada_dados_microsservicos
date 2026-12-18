**Dica 3: como resolver.** O segredo real fica na variável de ambiente
`WEBHOOK_SEGREDO` (veja o `docker-compose.yml`). Troque a linha por
`import os` e `SEGREDO = os.environ["WEBHOOK_SEGREDO"]` (ou use
`servicos.comum.assinatura.assinar`, que já lê essa variável). Rode de novo e confira.

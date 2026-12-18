**Dica 1: onde olhar.** Rode o script e veja o número de chamadas ao estoque.
O `chamados/s2.py` tenta cada item **várias vezes** (um laço de tentativas) e
nunca desiste: com N itens, são N × tentativas chamadas a um serviço que já
respondeu que está fora (`503`).

**Dica 1: onde olhar.** O `422` vem do contrato da API (o OpenAPI), não do banco.
Abra `http://localhost:9601/docs` e veja o que `POST /pedidos` exige no corpo.
Compare com o que o `chamados/j2.py` está mandando.

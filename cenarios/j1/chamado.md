# O parceiro não recebeu o aviso

**De:** Mariana, da Plataforma de Dados

> O parceiro de logística reclamou que **parou de receber os avisos** de pedido
> concluído desde ontem. Eu separei os avisos que ficaram para trás na tabela
> `chamados.avisos_pendentes` e escrevi um script para reenviar,
> `chamados/j1.py`, mas o parceiro **recusa todos** (o log mostra `401`). O
> endpoint é o mesmo de sempre. Dá uma olhada no que está errado no reenvio?

**Está resolvido quando:** o parceiro aceita os três avisos (todos com `200`) e
registra cada um, e nenhum aviso bom é perdido.

## Como resolver

1. Rode e leia o erro: `make rodar f=chamados/j1.py`
2. Corrija o `chamados/j1.py` (no seu editor) e rode de novo.
3. Confira: `make conferir c=j1`

Não mexa no serviço do parceiro: ele está certo em recusar um aviso que não
venha assinado como a Liga assina.

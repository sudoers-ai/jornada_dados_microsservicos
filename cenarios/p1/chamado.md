# A fila de avisos entope quando chega uma mensagem ruim

**De:** Mariana, da Plataforma de Dados

> O reenvio de avisos ao parceiro **para no meio** desde que entrou uma leva
> nova na fila (`chamados.fila_avisos`). O parceiro recebe os primeiros e
> depois **nada mais chega**. Tem uma mensagem defeituosa no meio da fila
> (veio sem o valor), e eu desconfio que ela trava tudo que vem atrás. O
> script é o `chamados/p1.py`. Não quero perder a mensagem ruim nem travar as
> boas. Como faço a fila continuar andando?

**Está resolvido quando:** os avisos bons saem todos (`200`) e o parceiro
registra cada um, e a mensagem ruim fica guardada numa fila morta — nada se
perde e nada trava.

## Como resolver

1. Rode e veja onde para: `make rodar f=chamados/p1.py`
2. Corrija o `chamados/p1.py` e rode de novo.
3. Confira: `make conferir c=p1`

Uma mensagem ruim não pode derrubar a fila inteira. O padrão é isolar a falha
de cada mensagem e mandar a que não dá para processar para uma **fila morta**
(dead-letter), em vez de parar tudo — ou pior, engolir o erro e perdê-la.

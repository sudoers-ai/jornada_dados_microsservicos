# 🎯 Os desafios

> ⬅️ [README principal](../README.md)

Terminada a trilha, começam os chamados do dia a dia. Alguém da Liga relata um
problema de verdade, **sem dizer a causa**. Você investiga sozinho e, se travar,
pede uma dica (são 3 por chamado).

```bash
make cenarios            # a lista e o que já foi resolvido
make cenario c=j1        # abre o chamado (cria o problema)
make rodar f=chamados/j1.py   # roda o seu script
make dica c=j1           # a proxima dica
make conferir c=j1       # resolveu? sem estragar o resto?
```

## 🟢 Júnior — "O primeiro chamado"

| | O chamado | Está resolvido quando |
|---|---|---|
| j1 | **O parceiro não recebeu o aviso** | o parceiro aceita os três avisos (200) e registra cada um |
| j2 | **A API de pedidos recusa a nossa carga** | a API aceita os três pedidos (202) e eles aparecem no serviço |
| j3 | **O faturamento da plataforma não bate com o financeiro** | o total conta o valor de cada pedido uma vez só |

## 🟡 Pleno e 🔴 Sênior

Chegam depois. Prévia dos temas:

- 🟡 **O cliente foi cobrado duas vezes** — idempotência no caminho de pagamento.
- 🔴 **O pedido existe, e o estoque não sabe** — a garantia de que todo pedido vira evento (outbox).

Quem estuda por conta própria usa os chamados sem código de abertura, sem prazo
e sem tokens de conhecimento. Na turma, quem abre cada nível é o Cogno.

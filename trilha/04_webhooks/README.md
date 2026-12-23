# 4️⃣ Webhooks assinados

> ⬅️ [3. Assíncrono](../03_assincrono/README.md) · [README principal](../../README.md) · Etapa 4 de 8

| | |
|---|---|
| **Serviços** | `pedido`, `parceiro` |
| **Você observa** | o parceiro aceita o aviso assinado e recusa o forjado |
| **A prova** | `make conferir e=4` |
| **Tempo** | 40 minutos |

## 🎯 Por que esta etapa existe

Quando o pedido conclui, a Liga **avisa um parceiro externo** (a logística) por
um *webhook*: uma chamada HTTP para um endereço do parceiro. Mas a internet é
aberta: qualquer um poderia mandar um aviso falso. Por isso a Liga **assina**
cada aviso com um segredo (HMAC-SHA256), no cabeçalho `X-Assinatura`. O
parceiro recalcula a assinatura com o mesmo segredo: se não bater, recusa com
`401`. Sem o segredo, não dá para forjar.

## ▶️ Passo a passo

1. Leia `servicos/comum/assinatura.py` (como se assina e se confere) e a função
   `notificar_parceiro` em `servicos/pedido/app.py`.
2. Leia `servicos/parceiro/app.py` (`POST /avisos`): ele confere a assinatura
   antes de aceitar.
3. Rode o fluxo desta etapa:

   ```bash
   make passo e=4
   ```

   Ele conclui um pedido (o parceiro recebe o aviso assinado) e, de propósito,
   manda um aviso **forjado** (assinatura errada). O parceiro recusa o forjado
   com `401`.

## ✍️ Sua vez

> **o código HTTP com que o parceiro recusou o aviso forjado**

```bash
make responder e=4 r=401
```

<!-- resposta: 401 -->

## ✅ A prova

```bash
make conferir e=4
```

```text
  ✅ o parceiro recebeu o aviso assinado do pedido e4-01
  ✅ e recusou o aviso forjado (sem a assinatura certa)
  ✅ a sua resposta (401) confere

✅ Etapa 4 concluida!
```

## 🧪 Experimente errar

No navegador (`http://localhost:9604/docs`), chame `POST /avisos` com qualquer
corpo e uma assinatura inventada. Vem `401`. É o parceiro protegendo a própria
porta — exatamente o que o chamado **j1** vai te pedir para consertar do lado de
quem envia.

## 🆘 Se deu errado

| O que apareceu | O que fazer |
|---|---|
| `não recebeu o aviso` | Rode `make passo e=4` |
| `nenhum aviso forjado foi recusado` | Rode `make passo e=4` de novo |

🧭 **Travou?** Não há gabarito para baixar: os tokens de conhecimento vêm do que você mesmo resolve. Leia o «Se deu errado» da etapa, rode `make conferir e=4` para ver o que falta e peça ajuda na **Recepção** da Liga (o grupo em que você entra pelo link que o Cogno te envia no privado ao entrar na Liga): cole essa saída e marque o Oráculo. Os colegas ajudam, e o Cogno responde com uma dica enigmática, nunca com a resposta pronta.

## ✅ Antes de seguir

* [ ] Sei o que é um webhook e por que ele é assinado
* [ ] Entendi o papel do HMAC e do segredo compartilhado
* [ ] `make conferir e=4` deu ✅

---

# ➡️ Continue em [trilha/05_idempotencia/README.md](../05_idempotencia/README.md)

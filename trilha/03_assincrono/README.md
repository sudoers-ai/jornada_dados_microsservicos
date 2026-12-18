# 3️⃣ Assíncrono: o pedido vira evento

> ⬅️ [2. A cascata](../02_a_cascata/README.md) · [README principal](../../README.md) · Etapa 3 de 8

| | |
|---|---|
| **Serviços** | `pedido`, `pagamento`, Kafka |
| **Você observa** | o pedido é aceito mesmo com o pagamento fora |
| **A prova** | `make conferir e=3` |
| **Tempo** | 40 minutos |

## 🎯 Por que esta etapa existe

Na etapa 2, o pagamento fora derrubava a compra. A saída é **parar de esperar**:
o `pedido` grava "recebido" e **publica um evento** numa fila (Kafka). Devolve
`202 Accepted` na hora. O `pagamento` consome o evento quando puder e, quando
aprova, publica de volta — e aí o pedido vira "concluído". A loja aceita a
compra mesmo com o pagamento fora: ele cobra depois.

## 📺 Antes de começar (opcional)

- [Streaming (Jornada Engenheiro de Dados)](https://www.youtube.com/watch?v=gnHJrsGMIQc&list=PLD3-a_5KsN3kBwoeBT78q1ZyARwtwhjwT&index=39)
- [Ferramentas para Realtime](https://www.youtube.com/watch?v=PHh2s2NsfoQ&list=PLD3-a_5KsN3kBwoeBT78q1ZyARwtwhjwT&index=36)

## ▶️ Passo a passo

1. Leia, em `servicos/pedido/app.py`, a função `_assincrono`: ela grava o pedido
   e, na **mesma transação**, uma linha na `pedido.outbox`; devolve `202`.
2. Leia o consumidor do pagamento em `servicos/pagamento/app.py`
   (`laco_consumidor`): ele lê o tópico `pagamentos`, cobra e publica em
   `concluidos`.
3. Rode o fluxo desta etapa:

   ```bash
   make passo e=3
   ```

   Ele desliga o pagamento, cria três pedidos **assíncronos** (aceitos com `202`),
   liga o pagamento de volta e espera os três chegarem a "concluído".

## ✍️ Sua vez

> **quantos pedidos foram aceitos (202) com o pagamento fora**

```bash
make responder e=3 r=3
```

<!-- resposta: 3 -->

## ✅ A prova

```bash
make conferir e=3
```

```text
  ✅ os 3 pedidos foram ACEITOS mesmo com o pagamento fora (202)
  ✅ e foram concluidos depois, quando o pagamento voltou
  ✅ a sua resposta (3) confere

✅ Etapa 3 concluida!
```

## 🧪 Experimente errar

Compare com a etapa 2: lá, o pagamento fora dava `502` e perdia a compra.
Aqui, o cliente nem percebe: o pedido entra e é cobrado quando o pagamento
voltar. É o desacoplamento no tempo que a fila traz.

## 🆘 Se deu errado

| O que apareceu | O que fazer |
|---|---|
| `nao foram recebidos` | Rode `make passo e=3`. O Kafka subiu? `make status` |
| `so N dos 3 ... concluido` | Espere alguns segundos (a fila está processando) e `make conferir e=3` de novo |
| Travei de vez | `make gabarito e=3` |

## ✅ Antes de seguir

* [ ] Sei a diferença entre `202 Accepted` (recebido) e `200` (concluído)
* [ ] Entendi o papel da fila (Kafka) no desacoplamento
* [ ] `make conferir e=3` deu ✅

---

# ➡️ Continue em [trilha/04_webhooks/README.md](../04_webhooks/README.md)

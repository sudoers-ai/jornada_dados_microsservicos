# 5️⃣ Duplicado e fora de ordem

> ⬅️ [4. Webhooks assinados](../04_webhooks/README.md) · [README principal](../../README.md) · Etapa 5 de 8

| | |
|---|---|
| **Serviços** | `pagamento`, Kafka |
| **Você observa** | o mesmo evento chega 3 vezes e cobra 1 |
| **A prova** | `make conferir e=5` |
| **Tempo** | 40 minutos |

## 🎯 Por que esta etapa existe

Fila garante entrega **pelo menos uma vez** — o que significa que o **mesmo
evento pode chegar mais de uma vez**, ou fora de ordem. Se o pagamento cobrasse
a cada entrega, o cliente pagaria em dobro. A defesa é a **idempotência**: o
consumidor guarda o `evento_id` que já processou e, se vê de novo, ignora.
Processar duas vezes tem o mesmo efeito de processar uma.

<!-- videos:inicio -->
## 🎬 Vídeos desta etapa

- [Jornada Engenheiro de Dados 05 - A importância da ACID](https://www.youtube.com/watch?v=3GlHqI0LP9w)
<!-- videos:fim -->

## ▶️ Passo a passo

1. Leia o `laco_consumidor` em `servicos/pagamento/app.py`: antes de cobrar,
   ele checa `pagamento.processados` (o `evento_id` já foi visto?).
2. Rode o fluxo desta etapa:

   ```bash
   make passo e=5
   ```

   Ele publica o **mesmo** evento de pagamento **três vezes** para o pedido
   `e5-01`. O resultado: **uma** cobrança só.

## ✍️ Sua vez

> **quantas cobranças o pedido e5-01 recebeu (depois de 3 entregas do mesmo evento)**

```bash
make responder e=5 r=1
```

<!-- resposta: 1 -->

## ✅ A prova

```bash
make conferir e=5
```

```text
  ✅ o mesmo evento chegou 3 vezes e ficou registrado uma vez (idempotencia)
  ✅ o pedido e5-01 foi cobrado exatamente 1 vez
  ✅ a sua resposta (1) confere

✅ Etapa 5 concluida!
```

## 🧪 Experimente errar

Imagine o consumidor sem a tabela `processados`: as três entregas virariam três
cobranças. A chave `evento_id` é o que transforma "pelo menos uma vez" em
"exatamente uma vez" do ponto de vista do negócio.

## 🆘 Se deu errado

| O que apareceu | O que fazer |
|---|---|
| `ainda não foi processado` | Rode `make passo e=5`. O Kafka está no ar? `make status` |
| `tem N cobrancas` | Rode `make passo e=5` de novo e confira |

🧭 **Travou?** Não há gabarito para baixar: os tokens de conhecimento vêm do que você mesmo resolve. Leia o «Se deu errado» da etapa, rode `make conferir e=5` para ver o que falta e peça ajuda na **Recepção** da Liga (o grupo em que você entra pelo link que o Cogno te envia no privado ao entrar na Liga): cole essa saída e marque o Oráculo. Os colegas ajudam, e o Cogno responde com uma dica enigmática, nunca com a resposta pronta.

## ✅ Antes de seguir

* [ ] Sei o que é entrega "pelo menos uma vez"
* [ ] Sei o que torna um consumidor idempotente
* [ ] `make conferir e=5` deu ✅

---

# ➡️ Continue em [trilha/06_versao_de_esquema/README.md](../06_versao_de_esquema/README.md)

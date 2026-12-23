# 8️⃣ Do serviço ao dado: a outbox

> ⬅️ [7. Resiliência](../07_resiliencia/README.md) · [README principal](../../README.md) · Etapa 8 de 8

| | |
|---|---|
| **Serviços** | `pedido`, `plataforma`, Kafka |
| **Você observa** | todo pedido gravado vira um evento — nenhum fica para trás |
| **A prova** | `make conferir e=8` |
| **Tempo** | 40 minutos |

## 🎯 Por que esta etapa existe

A plataforma de dados precisa de **todos** os pedidos — nem um a mais, nem um a
menos. Mas gravar no banco e publicar no Kafka são **dois sistemas diferentes**:
se o serviço cai entre um e outro, o pedido existe e o evento não (ou o
contrário). O padrão **outbox** resolve: o pedido e o evento são gravados na
**mesma transação** (a tabela `pedido.outbox`). Um publicador leva a outbox
para o Kafka depois, com calma. Nenhum pedido gravado fica sem evento.

<!-- videos:inicio -->
## 🎬 Vídeos desta etapa

- [Jornada Engenheiro de Dados 05 - A importância da ACID](https://www.youtube.com/watch?v=3GlHqI0LP9w)
<!-- videos:fim -->

## ▶️ Passo a passo

1. Leia, em `servicos/pedido/app.py`: a função `_assincrono` (pedido + outbox na
   mesma transação) e o `laco_publicador` (drena a outbox para o Kafka).
2. Leia `servicos/plataforma/app.py` (`laco_consumidor`): grava uma linha por
   pedido, de forma idempotente.
3. Rode o fluxo desta etapa:

   ```bash
   make passo e=8
   ```

   Ele cria cinco pedidos assíncronos e espera todos chegarem à plataforma. No
   fim, o número de pedidos concluídos é igual ao número de pedidos na
   plataforma, e a outbox está vazia (tudo foi enviado).

## ✍️ Sua vez

> **quantos pedidos do lote e8 chegaram à plataforma**

```bash
make responder e=8 r=5
```

<!-- resposta: 5 -->

## ✅ A prova

```bash
make conferir e=8
```

```text
  ✅ os 5 pedidos foram concluidos
  ✅ todos os 5 chegaram a plataforma: nenhum pedido ficou sem evento
  ✅ a outbox foi drenada: nada preso
  ✅ a sua resposta (5) confere

✅ Etapa 8 concluida!
```

## 🧪 Experimente errar

Sem a outbox, bastava o serviço cair entre o `INSERT` do pedido e o `publish`
no Kafka para o pedido sumir da plataforma. É exatamente a falha que o chamado
sênior "O pedido existe, e o estoque não sabe" investiga.

## 🆘 Se deu errado

| O que apareceu | O que fazer |
|---|---|
| `não foram concluídos` | Rode `make passo e=8`. `make status` |
| `so N dos 5 chegaram` | Espere a fila e `make conferir e=8` de novo |
| `evento(s) presos na outbox` | O publicador está rodando? `make logs s=pedido` |

🧭 **Travou?** Não há gabarito para baixar: os tokens de conhecimento vêm do que você mesmo resolve. Leia o «Se deu errado» da etapa, rode `make conferir e=8` para ver o que falta e peça ajuda na **Recepção** da Liga (o grupo em que você entra pelo link que o Cogno te envia no privado ao entrar na Liga): cole essa saída e marque o Oráculo. Os colegas ajudam, e o Cogno responde com uma dica enigmática, nunca com a resposta pronta.

## ✅ Antes de seguir

* [ ] Sei por que gravar no banco e publicar no Kafka não é atômico
* [ ] Entendi como a outbox garante "nenhum pedido sem evento"
* [ ] `make conferir e=8` deu ✅

---

# 🏁 Trilha completa

Você fechou as 8 etapas. Veja o placar com `make progresso` e confira tudo com
`make conferir`. Agora os chamados do dia a dia:

```bash
make cenarios        # a lista
make cenario c=j1    # o primeiro chamado
```

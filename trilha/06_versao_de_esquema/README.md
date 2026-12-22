# 6️⃣ Versão de esquema

> ⬅️ [5. Duplicado e fora de ordem](../05_idempotencia/README.md) · [README principal](../../README.md) · Etapa 6 de 8

| | |
|---|---|
| **Serviços** | `pedido`, `plataforma`, Kafka |
| **Você observa** | um campo novo entra sem quebrar quem lê a versão antiga |
| **A prova** | `make conferir e=6` |
| **Tempo** | 40 minutos |

## 🎯 Por que esta etapa existe

O evento de pedido ganhou um campo novo: `cupom`. Mas nem todo mundo foi
atualizado ao mesmo tempo. A regra de ouro é a **compatibilidade para trás**: um
campo novo é **opcional**, então quem lê a versão 1 (sem `cupom`) continua
funcionando, e quem lê a versão 2 aproveita o campo. Um **registro de esquemas**
(`plataforma.esquemas`) guarda as duas versões e diz que são compatíveis.

## ▶️ Passo a passo

1. Veja o campo opcional `cupom` no contrato `NovoPedido`
   (`servicos/comum/modelos.py`) e os dois esquemas registrados em
   `servicos/plataforma/app.py` (`ESQUEMA_V1` e `ESQUEMA_V2`).
2. Rode o fluxo desta etapa:

   ```bash
   make passo e=6
   ```

   Ele cria um pedido **com** cupom (versão 2) e um **sem** cupom (versão 1). A
   plataforma lê os dois: o v1 chega sem `cupom`, e tudo bem.

## ✍️ Sua vez

> **a versão do evento do pedido com cupom, como a plataforma gravou**

```bash
make responder e=6 r=2
```

<!-- resposta: 2 -->

## ✅ A prova

```bash
make conferir e=6
```

```text
  ✅ a plataforma leu o evento v2 (com cupom 'LIGA10')
  ✅ e leu tambem o evento v1 (sem cupom), sem quebrar
  ✅ o registro de esquemas tem as 2 versoes, compativeis
  ✅ a sua resposta (2) confere

✅ Etapa 6 concluida!
```

## 🧪 Experimente errar

Se `cupom` fosse **obrigatório** em vez de opcional, o evento v1 (sem o campo)
seria recusado, e o consumidor antigo quebraria. Campo novo compatível é campo
opcional.

## 🆘 Se deu errado

| O que apareceu | O que fazer |
|---|---|
| `ainda não chegou à plataforma` | Rode `make passo e=6`. `make status` |
| `deveria ter as versoes 1 e 2` | Recrie os serviços: `make consertar` |

🧭 **Travou?** Não há gabarito para baixar: os tokens de conhecimento vêm do que você mesmo resolve. Leia o «Se deu errado» da etapa, rode `make conferir e=6` para ver o que falta e peça ajuda na **Recepção** da Liga (o grupo em que você entra pelo link que o Cogno te envia no privado ao entrar na Liga): cole essa saída e marque o Oráculo. Os colegas ajudam, e o Cogno responde com uma dica enigmática, nunca com a resposta pronta.

## ✅ Antes de seguir

* [ ] Sei o que é compatibilidade para trás
* [ ] Sei por que um campo novo entra como opcional
* [ ] Entendi o papel de um registro de esquemas
* [ ] `make conferir e=6` deu ✅

---

# ➡️ Continue em [trilha/07_resiliencia/README.md](../07_resiliencia/README.md)

<!-- videos:inicio -->
## 🎬 Vídeos desta etapa

- [Contrato de Dados  Evite Problemas e Colabore Melhor](https://www.youtube.com/shorts/34VocKcma38) — corte rápido
<!-- videos:fim -->

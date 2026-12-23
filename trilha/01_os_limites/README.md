# 1️⃣ Os limites entre serviços

> ⬅️ [README principal](../../README.md) · Etapa 1 de 8 · **extra** (não conta na nota)

| | |
|---|---|
| **Serviços** | `pedido`, `estoque`, `pagamento` |
| **Você observa** | a compra feliz, síncrona, atravessando três serviços |
| **A prova** | `make conferir e=1` |
| **Tempo** | 30 minutos |

## 🎯 Por que esta etapa existe

A Liga era um sistema só. Virou **três serviços**, cada um dono do seu dado: o
`pedido` não enxerga a tabela do `pagamento`, e o `pagamento` não enxerga a do
`estoque`. Eles só conversam por **contrato**: uma API com um corpo combinado
(o OpenAPI). Esta etapa mostra a compra funcionando do jeito mais simples:
o `pedido` chama o `estoque` e o `pagamento`, um atrás do outro, na mesma
requisição (**síncrono**).

Abra o contrato de cada serviço no navegador: `http://localhost:9601/docs`
(pedido), `9602` (pagamento), `9603` (estoque). É o OpenAPI: o que entra, o
que sai, o que é recusado.

## ▶️ Passo a passo

1. Suba tudo com `make subir` e confira que está no ar: `make status`.
2. Leia o código do serviço de pedido em `servicos/pedido/app.py` (a função
   `_sincrono`): ele reserva no estoque e cobra no pagamento, nessa ordem.
3. Rode o fluxo de referência desta etapa:

   ```bash
   make passo e=1
   ```

   Ele cria três pedidos síncronos (120, 130 e 140 reais). Veja que cada um foi
   concluído e que cada serviço gravou **no seu próprio schema** (uma reserva no
   estoque, uma cobrança no pagamento).

## ✍️ Sua vez

O `make passo` termina mostrando um número. A pergunta desta etapa:

> **a soma cobrada dos três pedidos (em reais, número inteiro)**

Grave a sua resposta:

```bash
make responder e=1 r=390
```

<!-- resposta: 390 -->

## ✅ A prova

```bash
make conferir e=1
```

```text
  ✅ os 3 pedidos passaram por estoque e pagamento e foram concluidos
  ✅ cada servico e dono do SEU dado: 3 reservas (estoque) e 3 cobrancas (pagamento)
  ✅ o contrato OpenAPI do pedido expoe POST /pedidos
  ✅ a sua resposta (390) confere

✅ Etapa 1 concluida!
```

## 🧪 Experimente errar

No navegador (`http://localhost:9601/docs`), chame `POST /pedidos` com `itens`
vazio. O contrato recusa com **422**, antes de tocar no banco: é o OpenAPI
fazendo o seu papel.

## 🆘 Se deu errado

| O que apareceu | O que fazer |
|---|---|
| `os 3 pedidos ... não foram concluídos` | Rode `make passo e=1`. O ambiente está no ar? `make status` |
| `falta a sua resposta` | `make responder e=1 r=390` |

🧭 **Travou?** Não há gabarito para baixar: os tokens de conhecimento vêm do que você mesmo resolve. Leia o «Se deu errado» da etapa, rode `make conferir e=1` para ver o que falta e peça ajuda na **Recepção** da Liga (o grupo em que você entra pelo link que o Cogno te envia no privado ao entrar na Liga): cole essa saída e marque o Oráculo. Os colegas ajudam, e o Cogno responde com uma dica enigmática, nunca com a resposta pronta.

## ✅ Antes de seguir

* [ ] Sei o que quer dizer "cada serviço é dono do seu dado"
* [ ] Vi o OpenAPI de cada serviço em `/docs`
* [ ] Entendi o que é uma chamada **síncrona**
* [ ] `make conferir e=1` deu ✅

---

# ➡️ Continue em [trilha/02_a_cascata/README.md](../02_a_cascata/README.md)

<!-- videos:inicio -->
## 🎬 Vídeos desta etapa

- [Contrato de Dados  Evite Problemas e Colabore Melhor](https://www.youtube.com/shorts/34VocKcma38) — corte rápido
<!-- videos:fim -->

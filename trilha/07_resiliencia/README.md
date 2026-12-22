# 7️⃣ Resiliência: timeout, retentativa e disjuntor

> ⬅️ [6. Versão de esquema](../06_versao_de_esquema/README.md) · [README principal](../../README.md) · Etapa 7 de 8

| | |
|---|---|
| **Serviços** | `pedido`, `estoque` |
| **Você observa** | o estoque cai, o disjuntor abre, e o pedido não trava |
| **A prova** | `make conferir e=7` |
| **Tempo** | 40 minutos |

## 🎯 Por que esta etapa existe

Quando um serviço fica lento ou cai, quem o chama **não pode ficar pendurado**
esperando — senão a falha de um derruba todos (o efeito dominó). Três defesas,
juntas: **timeout** (não espero mais que X), **retentativa** (tento de novo,
mas sem exagero) e **disjuntor** (*circuit breaker*): depois de algumas falhas
seguidas, paro de chamar o serviço por um tempo e **falho rápido**, sem nem
tentar. Assim o `pedido` continua de pé mesmo com o `estoque` fora.

## ▶️ Passo a passo

1. Leia, em `servicos/pedido/app.py`, as funções do disjuntor (`_permite`,
   `_falha`, `_sucesso`, `chamar`): depois de 3 falhas, o circuito **abre**.
2. Rode o fluxo desta etapa:

   ```bash
   make passo e=7
   ```

   Ele desliga o estoque e tenta seis pedidos síncronos. As três primeiras
   chamadas falham e **abrem o disjuntor**; as seguintes falham na hora, sem
   chamar o estoque. Repare como os seis pedidos respondem em menos de 1 segundo
   no total — nada ficou travado.

## ✍️ Sua vez

> **quantas falhas seguidas são necessárias para o disjuntor abrir**

```bash
make responder e=7 r=3
```

<!-- resposta: 3 -->

## ✅ A prova

```bash
make conferir e=7
```

```text
  ✅ o disjuntor do estoque abriu depois das falhas seguidas
  ✅ e o servico de pedido continuou de pe: a falha de um nao derrubou os outros
  ✅ a sua resposta (3) confere

✅ Etapa 7 concluida!
```

## 🧪 Experimente errar

Sem disjuntor nem timeout, cada pedido ficaria esperando o estoque responder.
Com muitos pedidos, o serviço de pedido esgotaria as conexões e cairia também —
por culpa de um vizinho. O disjuntor é o que corta esse contágio.

## 🆘 Se deu errado

| O que apareceu | O que fazer |
|---|---|
| `o disjuntor ... não abriu` | Rode `make passo e=7` |
| `o servico de pedido nao respondeu` | `make status`; se preciso, `make consertar` |

🧭 **Travou?** Não há gabarito para baixar: os tokens de conhecimento vêm do que você mesmo resolve. Leia o «Se deu errado» da etapa, rode `make conferir e=7` para ver o que falta e peça ajuda na **Recepção** da Liga (o grupo em que você entra pelo link que o Cogno te envia no privado ao entrar na Liga): cole essa saída e marque o Oráculo. Os colegas ajudam, e o Cogno responde com uma dica enigmática, nunca com a resposta pronta.

## ✅ Antes de seguir

* [ ] Sei o que fazem o timeout, a retentativa e o disjuntor
* [ ] Entendi por que falhar rápido protege os outros serviços
* [ ] `make conferir e=7` deu ✅

---

# ➡️ Continue em [trilha/08_do_servico_ao_dado/README.md](../08_do_servico_ao_dado/README.md)

# 2️⃣ A cascata

> ⬅️ [1. Os limites](../01_os_limites/README.md) · Etapa 2 de 8 · **extra** (não conta na nota)

| | |
|---|---|
| **Serviços** | `pedido`, `estoque`, `pagamento` |
| **Você observa** | o pagamento cai, e o pedido cai junto |
| **A prova** | `make conferir e=2` |
| **Tempo** | 30 minutos |

## 🎯 Por que esta etapa existe

A compra síncrona da etapa 1 é simples, mas **acoplada**: o pedido só termina se
o pagamento responder **na hora**. Esta etapa reproduz a dor: com o pagamento
fora do ar, o pedido falha junto. E mostra o cuidado que não pode faltar: quando
a compra falha no meio, o que já foi feito precisa ser **desfeito** (a reserva
no estoque é solta). Nada pode ficar pela metade.

Isso é uma *saga* no seu tamanho mínimo: um passo que compensa o passo anterior.

## ▶️ Passo a passo

1. Leia, em `servicos/pedido/app.py`, a função `_sincrono`: repare no `except`,
   onde a reserva é cancelada (`DELETE /reservas/{id}`) quando o pagamento falha.
2. Rode o fluxo desta etapa:

   ```bash
   make passo e=2
   ```

   Ele desliga o pagamento (`POST /modo?fora=true`), tenta dois pedidos síncronos
   e liga o pagamento de volta. Os dois pedidos falham (`502`), e **nenhuma
   reserva fica pendurada** no estoque.

## ✍️ Sua vez

> **quantas reservas ficaram penduradas (no estoque, status "reservado") depois
> das compras que falharam**

```bash
make responder e=2 r=0
```

<!-- resposta: 0 -->

## ✅ A prova

```bash
make conferir e=2
```

```text
  ✅ com o pagamento fora, os 2 pedidos sincronos falharam junto
  ✅ nenhuma reserva ficou pendurada: a falha foi compensada
  ✅ a sua resposta (0) confere

✅ Etapa 2 concluida!
```

## 🧪 Experimente errar

Imagine que o `except` não cancelasse a reserva. O estoque ficaria "vendido"
para um pedido que nunca aconteceu. Esse é o tipo de inconsistência que o
próximo passo da trilha ataca de outra forma: parando de depender do pagamento
na hora.

## 🆘 Se deu errado

| O que apareceu | O que fazer |
|---|---|
| `os 2 pedidos ... não falharam` | Rode `make passo e=2` |
| `reserva(s) ficaram penduradas` | O pagamento voltou a ligar? Rode `make passo e=2` de novo |

🧭 **Travou?** Não há gabarito para baixar: os tokens de conhecimento vêm do que você mesmo resolve. Leia o «Se deu errado» da etapa, rode `make conferir e=2` para ver o que falta e peça ajuda na **Recepção** da Liga (o grupo em que você entra pelo link que o Cogno te envia no privado ao entrar na Liga): cole essa saída e marque o Oráculo. Os colegas ajudam, e o Cogno responde com uma dica enigmática, nunca com a resposta pronta.

## ✅ Antes de seguir

* [ ] Sei o que é acoplamento temporal (depender da resposta na hora)
* [ ] Entendi por que a reserva precisa ser compensada
* [ ] `make conferir e=2` deu ✅

---

# ➡️ Continue em [trilha/03_assincrono/README.md](../03_assincrono/README.md)

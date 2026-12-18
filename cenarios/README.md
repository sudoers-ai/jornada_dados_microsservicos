# 🚨 Os chamados do dia a dia: como são feitos

> ⬅️ [README principal](../README.md)

Para quem mantém o repositório. O aluno usa só os comandos do README.

## Um chamado é uma pasta

| Arquivo | O que é |
|---|---|
| `chamado.md` | o pedido: `# Título`, `**De:** quem pediu`, o que é "resolvido" e o passo a passo |
| `dica1.md` a `dica3.md` | onde olhar, o que está errado, como resolver |
| `modelo.py` | o script do aluno, com o defeito: o `make cenario` copia para `chamados/<c>.py` |
| `cenario.py` | `abrir()`, `desfazer()` e `conferir(aberto_em)`, que devolve `[(ok, texto)]` |

O motor é `liga/cenarios.py` (Python, no container `lab`), o mesmo desenho do
`jornada_dados_modelagem_ds` e do `jornada_dados_ml`. Um pré-requisito que falta
vira `Recusa("o que fazer")`. O estado fica em `.cenarios.json` e `chamados/`, os
dois fora do git. O que o chamado cria fica no schema `chamados` do banco; cada
`abrir()` usa ids novos, então um chamado reaberto não confunde o anterior.

## As regras

* **Nenhum atalho resolve.** O `make gabarito` (da trilha) não fecha chamado.
* **Só vale com o chamado aberto:** o `conferir` recusa quando o problema não foi criado.
* **A conferência prova de verdade:** o j1 confirma com o próprio parceiro que o aviso chegou; o j2, que o pedido entrou na API.
* **A última linha diz o que falta,** em português: é ela que a Jornada mostra.
* **O repositório não sabe de tokens.** O relógio, o preço das dicas e os tokens de conhecimento são da Jornada.
* **Sem solução aqui:** o repositório é público. As soluções ficam num lugar privado.

## Os três do Júnior

| | O chamado | O que há por trás | O que o `abrir()` cria |
|---|---|---|---|
| `j1` | O parceiro não recebeu o aviso | o reenvio assina com o segredo errado (401) | `chamados.avisos_pendentes` |
| `j2` | A API de pedidos recusa a nossa carga | o corpo vai sem `itens` (422, o contrato) | `chamados.pedidos_entrada` |
| `j3` | O faturamento da plataforma não bate | há um evento por item, e a soma conta o pedido várias vezes | `chamados.eventos_itens` |

A conferência reprova também quem resolve estragando (o j1 com a assinatura
errada, o j2 com item inválido, o j3 ainda inflado).

## Os três do Pleno

| | O chamado | O que há por trás | O que o `abrir()` cria |
|---|---|---|---|
| `p1` | A fila de avisos entope numa mensagem ruim | o `try` cobre o lote todo: uma mensagem presa segura as de trás (head-of-line); falta dead-letter | `chamados.fila_avisos` |
| `p2` | O mesmo pedido foi cobrado duas vezes | o consumidor não é idempotente: conta cada retentativa (mesmo `evento_id`) | `chamados.pagamentos_evento` |
| `p3` | O consumidor novo parou de ler os pedidos antigos | lê `payload["cupom"]` e estoura na v1 (sem o campo): falta compatibilidade | `chamados.eventos_versao` |

A conferência reprova também quem resolve estragando (o `p1` que engole a
mensagem ruim em vez de guardá-la, o `p2` com `DISTINCT *` que não junta as
retentativas, o `p3` que ignora o cupom novo da v2).

## Os três do Sênior

| | O chamado | O que há por trás | O que o `abrir()` cria |
|---|---|---|---|
| `s1` | Alguns pedidos nunca chegaram ao lake | publicação fora da transação (outbox): eventos perdidos e um duplicado; falta reconciliar de forma idempotente | `chamados.pedidos_fonte`, `chamados.outbox_evento` |
| `s2` | O lote martela o estoque que já caiu | retry sem disjuntor: N × tentativas num serviço fora; falta circuit breaker | `chamados.lote_reservas` (e põe o estoque fora do ar) |
| `s3` | Dado fora do contrato chegou até o relatório | o lake aceita tudo: falta o gate que valida o contrato do evento | `chamados.eventos_contrato` |

A conferência reprova também quem resolve estragando (o `s1` que entrega sem
deduplicar, o `s2` sem o disjuntor, o `s3` que valida só um campo).

O `s2` desliga o estoque de verdade no `abrir()` e o religa no `desfazer()`:
o chamado não deixa nenhum serviço fora do ar depois de fechado.

## Testar

```bash
make testar-cenarios            # abre, reprova, pede as 3 dicas e desfaz cada chamado
make testar-cenarios s=PASTA    # e roda PASTA/<c>.py (passa) e PASTA/<c>.errada.py (reprova)
```

O teste guarda e devolve o estado do aluno, e falha se o desfazer deixar alguma
tabela no schema `chamados`.

# 🛰️ Liga Sudoers — Microsserviços e integração por API e eventos
> 🗺️ **Na Jornada, este curso é «Quando o pagamento cai, tudo para».** Você separa os serviços e faz o pedido virar evento confiável, que chega ao parceiro e ao lago sem se perder nem duplicar.
> Veja onde ele fica no [Mapa da Jornada](https://sudoers-ai.github.io/#/mapa/jornada_dados_microsservicos) e [como a Jornada funciona](https://sudoers-ai.github.io/#/como).

> Parte da **Jornada de Dados** · Módulo 3
>
> O pedido da Liga chama **estoque**, **pagamento** e **entrega** em fila. O
> pagamento cai, e ninguém compra nada. Nesta disciplina você aprende a quebrar
> esse acoplamento: contratos, eventos, webhooks assinados, idempotência,
> versão de esquema, resiliência e a outbox que leva o dado do serviço à
> plataforma.

Repositório **autocontido** e **100% Docker**: não depende de nenhum outro
repositório no ar. Você não instala nada na máquina além do Docker.

## 🗺️ O cenário

A loja da Liga é feita de serviços pequenos, cada um dono do seu dado:

| Serviço | O que faz | Porta (OpenAPI) |
|---|---|---|
| `pedido` | recebe a compra e orquestra o resto | http://localhost:9601/docs |
| `pagamento` | cobra (síncrono e por evento) | http://localhost:9602/docs |
| `estoque` | reserva os itens | http://localhost:9603/docs |
| `parceiro` | o parceiro externo, recebe o aviso assinado | http://localhost:9604/docs |
| `plataforma` | consome os eventos e grava no lake | http://localhost:9605/docs |

Entre eles, um **Kafka** de um nó só (KRaft, sem Zookeeper) carrega os eventos,
e um **PostgreSQL** guarda o schema de cada serviço.

## 🚀 Instalar

Você vai precisar do Docker aberto. Só isso.

```bash
make verificar      # confere Docker, portas (9600-9619) e memória
make instalar       # baixa as ferramentas prontas da Jornada (só na primeira vez)
make subir          # liga tudo e deixa o ambiente pronto com os dados da Liga
make status         # onde eu parei?
```

Pronto. Comece pela primeira pasta da trilha:
[trilha/01_os_limites/README.md](trilha/01_os_limites/README.md).

> **Windows?** Use o WSL2. O passo a passo está em [docs/windows.md](docs/windows.md).
>
> Dica: se um dia aparecer "há versão nova", é porque a Jornada melhorou as
> ferramentas. Enquanto você estiver no meio de um desafio, nada muda. Quando
> quiser atualizar, feche os desafios abertos e rode `make atualizar`.

**Requisitos:** cabe numa máquina de **8 GB** de RAM (em uso: ~2,5 GB, com o
Kafka, o Postgres e os seis serviços) e pede **~2 GB de disco** para as imagens
da Jornada (baixadas uma vez só).

## 🧭 A trilha (o passo a passo)

Oito etapas. As duas primeiras montam e reproduzem o problema (são **extras**,
não contam na nota); as seis seguintes constroem as soluções e **contam**.

| Etapa | O que você vê | Conta? | A prova |
|---|---|---|---|
| 1 | [Os limites entre serviços](trilha/01_os_limites/README.md) | extra | `make conferir e=1` |
| 2 | [A cascata](trilha/02_a_cascata/README.md) | extra | `make conferir e=2` |
| 3 | [Assíncrono: o pedido vira evento](trilha/03_assincrono/README.md) | ✅ | `make conferir e=3` |
| 4 | [Webhooks assinados](trilha/04_webhooks/README.md) | ✅ | `make conferir e=4` |
| 5 | [Duplicado e fora de ordem](trilha/05_idempotencia/README.md) | ✅ | `make conferir e=5` |
| 6 | [Versão de esquema](trilha/06_versao_de_esquema/README.md) | ✅ | `make conferir e=6` |
| 7 | [Resiliência](trilha/07_resiliencia/README.md) | ✅ | `make conferir e=7` |
| 8 | [Do serviço ao dado: a outbox](trilha/08_do_servico_ao_dado/README.md) | ✅ | `make conferir e=8` |

Em cada etapa você **lê** o código do serviço, **roda** o fluxo (`make passo e=N`),
**grava** a sua resposta (`make responder e=N r=...`) e **confere**
(`make conferir e=N`).

🧭 **Travou?** Não há gabarito para baixar: os tokens de conhecimento vêm do que você mesmo resolve. Leia o «Se deu errado» da etapa, rode `make conferir e=N` para ver o que falta e peça ajuda na **Recepção** da Liga (o grupo em que você entra pelo link que o Cogno te envia no privado ao entrar na Liga): cole essa saída e marque o Oráculo. Os colegas ajudam, e o Cogno responde com uma dica enigmática, nunca com a resposta pronta.

## 🚨 Os chamados do dia a dia

Terminada a trilha, chegam os chamados: alguém da Liga relata um problema, sem
dizer a causa. Você investiga e, se travar, pede uma dica.

```bash
make cenarios            # a lista
make cenario c=j1        # abre um chamado (cria o problema de verdade)
make rodar f=chamados/j1.py   # roda o seu script
make dica c=j1           # a próxima dica (são 3)
make conferir c=j1       # resolveu? sem estragar o resto?
make cenario c=0         # desfaz os chamados abertos
```

Começa pelo nível 🟢 **Júnior** (j1 a j3). Os níveis 🟡 Pleno e 🔴 Sênior chegam
depois. Veja [cenarios/README.md](cenarios/README.md) e
[desafios/desafios.md](desafios/desafios.md).

## 🧰 Todos os comandos

`make ajuda` lista tudo. Os principais estão em [docs/comandos.md](docs/comandos.md).

| Comando | O que faz |
|---|---|
| `make subir` / `make derruba` / `make limpar` | sobe / para / apaga o ambiente |
| `make status` / `make progresso` | onde eu parei / o placar |
| `make conferir e=N` | a prova de uma etapa |
| `make passo e=N` / `make responder e=N r=...` | rodar / responder |
| `make cenario` / `make dica` / `make conferir c=` / `make rodar` | os chamados |
| `make psql` / `make logs s=` / `make diagnostico` | banco / logs / diagnóstico |

## 💾 Dados iguais em qualquer máquina

O catálogo de produtos e os clientes dos pedidos vêm do **momento** congelado da
Liga (`v1-padrao-2026-09`: os 200 produtos e os 500 clientes do universo), que
chega imutável na imagem `liga-dados`. Os fluxos usam pedidos de valores fixos e
sementes estáveis. A conferência é a mesma para todo mundo: não há nada para
baixar que mude de um dia para o outro.

## 📺 Recursos complementares

As aulas do canal [@TalkSudoers](https://www.youtube.com/@TalkSudoers) complementam esta
disciplina. Nem toda etapa tem uma aula dedicada; cada roteiro mostra os vídeos da sua. Aqui
ficam os cortes de apoio e as aulas para aprofundar.

<!-- videos:inicio apoio -->
## 📚 Material de apoio

Cortes rápidos sobre integração entre serviços, contratos e eventos.

**Integração, contratos e eventos**

- [Contrato de Dados  Evite Problemas e Colabore Melhor](https://www.youtube.com/shorts/34VocKcma38)
- [Streaming de Dados](https://www.youtube.com/shorts/4Sd3pMO16Ak)
<!-- videos:fim apoio -->

<!-- videos:inicio aprofundar -->
## Para aprofundar

Aulas e artigos mais longos, para quem quer ir além da trilha.

**Eventos e tempo real**

- [Aula 18 -  Ferramentas para Realtime](https://www.youtube.com/watch?v=PHh2s2NsfoQ)

**Protocolos da conexão**

- [Capítulo 2: As Rotas do Comércio e os Protocolos da Conexão](https://medium.com/@aquino.vale/cap%C3%ADtulo-2-as-rotas-do-com%C3%A9rcio-e-os-protocolos-da-conex%C3%A3o-5638d79707ac) — artigo
<!-- videos:fim aprofundar -->

## 📚 Mais

- [docs/glossario.md](docs/glossario.md) — os termos (síncrono, evento, outbox, idempotência...)
- [docs/faq.md](docs/faq.md) — o que mais trava e como sair
- [docs/perfis.md](docs/perfis.md) — por onde cada perfil pode começar
- [docs/checklist.md](docs/checklist.md) — a lista de quem mantém o repositório

> A Liga Sudoers é o universo das disciplinas da Jornada. Os tokens de
> conhecimento, os níveis e os prazos ficam no app (a Jornada); este
> repositório só sabe de etapas e chamados.

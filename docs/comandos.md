# 🧰 Os comandos

> ⬅️ [README principal](../README.md)

Todo `make` é um atalho para comandos `docker`. `make ajuda` lista tudo.

## Ambiente

| Comando | O que faz |
|---|---|
| `make verificar` | confere Docker, portas (9600-9619) e memória antes de subir |
| `make instalar` | baixa as imagens da família da Jornada (só na primeira vez) |
| `make subir` | sobe os serviços (já instalados) e espera ficarem prontos |
| `make status` | os serviços e o seu placar |
| `make enderecos` | os endereços (OpenAPI) de cada serviço |
| `make derruba` | para os containers, mantendo os dados |
| `make limpar` | para tudo e apaga o banco e os eventos (os seus arquivos continuam) |
| `make consertar` | recria os containers sem apagar os dados |
| `make logs s=pedido` | segue os logs de um serviço |
| `make diagnostico` | junta tudo para o instrutor te ajudar |
| `make psql` | abre o `psql` no banco |

## Família e momento (as ferramentas e os dados da Liga)

| Comando | O que faz |
|---|---|
| `make instalar` | baixa as imagens da família da Jornada (só na primeira vez) |
| `make atualizar` | troca para uma versão nova (recusa com chamado aberto) |
| `make restaurar-momento` | recarrega o catálogo e os clientes do momento original |
| `make conferir-momento` | confere que o momento carregado bate com o do curso |

## A trilha

| Comando | O que faz |
|---|---|
| `make passo e=3` | roda o fluxo de referência da etapa e mostra o resultado |
| `make responder e=3 r=3` | grava a sua resposta da etapa |
| `make conferir e=3` | a prova da etapa (ou `make conferir` para todas) |
| `make gabarito e=3` | roda o fluxo e grava a resposta certa, para destravar |
| `make progresso` | o seu placar |

## Os chamados

| Comando | O que faz |
|---|---|
| `make cenarios` | a lista de chamados |
| `make cenario c=j1` | abre um chamado (`c=0` desfaz os abertos) |
| `make rodar f=chamados/j1.py` | roda o seu script |
| `make dica c=j1` | a próxima dica |
| `make conferir c=j1` | resolveu? sem estragar o resto? |

## Manutenção (de quem cuida do repositório)

| Comando | O que faz |
|---|---|
| `make testar-trilha` | roda a trilha do zero e confere |
| `make testar-cenarios s=PASTA` | testa os chamados com as soluções |
| `make testar-docs` | confere a documentação (sem Docker) |

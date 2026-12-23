# ==========================================================================
# Liga Sudoers - Microsservicos e integracao por API e eventos - atalhos
#
#   make ajuda      lista tudo
#
# Todo `make` corresponde a comandos `docker` (veja docs/comandos.md).
# ==========================================================================
.DEFAULT_GOAL := ajuda
SHELL := /bin/bash
DC    := docker compose
LAB   := $(DC) exec -T lab python

# as pecas comuns da familia (imagens + momento): instalar, atualizar,
# restaurar-momento, conferir-momento, liga-momento-instalado.
# Esta disciplina NAO carrega o momento no Postgres (cada servico e dono do
# seu schema): o catalogo (200 produtos) e os 500 clientes vem imutaveis na
# imagem liga-dados, num volume so-leitura, e o lab so os LE. Por isso o
# "banco" do liga.mk aponta para o servico liga-dados, e o momento e lido e
# conferido por liga.momento, no container lab.
LIGA_SERVICO_BANCO := liga-dados
LIGA_VOLUME_BANCO  := momento
LIGA_CMD_MOMENTO   := $(DC) exec -T lab python -m liga.momento qual
LIGA_CMD_CONFERIR  := $(DC) exec -T lab python -m liga.momento conferir
include liga.mk

# o lab roda com o SEU usuario: os arquivos que ele grava em /app (a pasta
# chamados/, o .cenarios.json) continuam seus, mesmo com UID != 1000 (ex.: runner)
export UID := $(shell id -u)
export GID := $(shell id -g)

$(shell [ -f .env ] || cp .env.example .env 2>/dev/null)
-include .env

.PHONY: ajuda verificar instalar subir status derruba limpar logs consertar diagnostico enderecos psql \
        conferir passo responder progresso cenario dica cenarios rodar \
        testar-trilha testar-cenarios testar-docs testar-sem-solucao testar-com-solucao

ajuda:  ## mostra esta ajuda
	@echo ""
	@echo "  Liga Sudoers - Microsservicos"
	@echo "  ---------------------------------------------------------------"
	@grep -hE '^[a-zA-Z0-9_-]+:.*?## .*$$' $(MAKEFILE_LIST) \
	  | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[1m%-16s\033[0m %s\n", $$1, $$2}'
	@echo ""

# ---------------------------------------------------------------- ambiente
verificar:   ## confere Docker, portas e memoria ANTES de subir
	@bash scripts/verificar.sh

subir: .liga.lock liga-aviso  ## sobe os servicos (ja instalados) e espera ficarem prontos
	$(DC) up -d
	@echo "aguardando os containers ficarem prontos..."
	@bash scripts/esperar.sh
	@$(MAKE) --no-print-directory enderecos
	@echo "  Comece em trilha/01_os_limites/README.md"
	@echo ""

status:      ## onde eu parei? os servicos e o seu placar
	@bash scripts/status.sh

enderecos:   ## mostra os enderecos (OpenAPI) de cada servico
	@echo ""
	@echo "  pedido      http://localhost:$${PORTA_PEDIDO:-9601}/docs"
	@echo "  pagamento   http://localhost:$${PORTA_PAGAMENTO:-9602}/docs"
	@echo "  estoque     http://localhost:$${PORTA_ESTOQUE:-9603}/docs"
	@echo "  parceiro    http://localhost:$${PORTA_PARCEIRO:-9604}/docs"
	@echo "  plataforma  http://localhost:$${PORTA_PLATAFORMA:-9605}/docs"
	@echo ""

derruba:     ## para os containers (MANTEM os dados e o seu trabalho)
	$(DC) down

limpar:      ## para tudo e APAGA o banco e os eventos (os seus arquivos continuam)
	@SIM=$(SIM) bash scripts/limpar.sh

logs:        ## segue os logs de um servico (make logs s=pedido)
	$(DC) logs -f $(s)

consertar:   ## recria os containers (NAO apaga os dados)
	$(DC) up -d --force-recreate
	@bash scripts/esperar.sh

diagnostico: ## junta tudo que o instrutor precisa para te ajudar
	@bash scripts/diagnostico.sh

psql:        ## abre o psql no banco (saia com \q)
	@docker exec -it microsservicos_postgres psql -U sudoers -d liga

# ---------------------------------------------------------------- provas
conferir:    ## confere uma etapa (make conferir e=3), todas (make conferir) ou um chamado (make conferir c=j1)
	@if [ -n "$(c)" ]; then $(LAB) -m liga.cenarios conferir "$(c)"; else $(LAB) -m liga.conferir $(e); fi

passo:       ## roda o fluxo de referencia de uma etapa e mostra o resultado (make passo e=3)
	@test -n "$(e)" || (echo "uso: make passo e=<numero da etapa>" && exit 1)
	@$(LAB) -m liga.passo $(e)

responder:   ## grava a sua resposta de uma etapa (make responder e=3 r=3)
	@test -n "$(e)" || (echo "uso: make responder e=<etapa> r=<valor>" && exit 1)
	@$(LAB) -m liga.responder $(e) "$(r)"

progresso:   ## o seu placar na trilha
	@$(LAB) -m liga.progresso

# ---------------------------------------------------------- chamados do dia a dia
cenario:     ## abre um chamado do dia a dia (make cenario c=j1); c=0 desfaz os abertos
	@test -n "$(c)" || (echo "uso: make cenario c=j1   (c=0 desfaz; a lista: make cenarios)" && exit 1)
	@$(LAB) -m liga.cenarios abrir "$(c)"

dica:        ## a proxima dica de um chamado (make dica c=j1)
	@test -n "$(c)" || (echo "uso: make dica c=j1" && exit 1)
	@$(LAB) -m liga.cenarios dica "$(c)"

cenarios:    ## os chamados do dia a dia: abertos, resolvidos e as dicas vistas
	@$(LAB) -m liga.cenarios listar

rodar:       ## roda um arquivo .py no container (make rodar f=chamados/j1.py)
	@test -n "$(f)" || (echo "uso: make rodar f=chamados/j1.py" && exit 1)
	@$(LAB) -c "import runpy; runpy.run_path('$(f)', run_name='__main__')"

# -------------------------------------------------------------- manutencao
testar-trilha:   ## (manutencao) roda a trilha do zero e confere as etapas (SOLUCOES=<pasta>)
	@test -n "$(SOLUCOES)" || (echo "uso: make testar-trilha SOLUCOES=<pasta das solucoes>" && exit 1)
	@bash scripts/trilha_privada.sh "$(SOLUCOES)" $(LAB) tests/testar_trilha.py

testar-cenarios: ## (manutencao) abre, reprova e desfaz cada chamado; s=PASTA testa tambem as solucoes
	@rm -rf saida/solucoes; if [ -n "$(s)" ]; then mkdir -p saida && cp -r "$(s)" saida/solucoes; fi
	@$(LAB) tests/testar_cenarios.py $(if $(s),--solucoes saida/solucoes); r=$$?; rm -rf saida/solucoes; exit $$r

testar-docs:     ## (manutencao) sentinela da familia + links, comandos e numeros da documentacao
	@python3 checar_familia.py
	@python3 tests/conferir_docs.py
	@python3 tests/test_voltar.py
	@python3 tests/test_recusa.py
	@$(MAKE) --no-print-directory conferir-videos

# -------------------------------------------------------- provas (publico/privado)
testar-sem-solucao: ## (prova publica) etapas e chamados reprovam sem nada feito + docs
	@[ "$$CI" = "true" ] || [ "$$SIM" = "1" ] || { \
	  echo ""; \
	  echo "  Este teste apaga o seu trabalho: zera as tabelas dos serviços (pedido, estoque,"; \
	  echo "  pagamento, parceiro e plataforma) e apaga as suas respostas em respostas/."; \
	  echo "  Para rodar mesmo assim: SIM=1 make testar-sem-solucao"; \
	  echo ""; exit 1; }
	@$(MAKE) --no-print-directory subir
	@$(LAB) tests/testar_trilha.py --so-reprova
	@$(LAB) tests/testar_cenarios.py
	@$(MAKE) --no-print-directory testar-docs

testar-com-solucao: subir ## (prova privada) aplica as solucoes: aprovam, e as erradas reprovam (SOLUCOES=<pasta>)
	@test -n "$(SOLUCOES)" || (echo "uso: make testar-com-solucao SOLUCOES=<pasta das solucoes>" && exit 1)
	@test -d "$(SOLUCOES)" || { echo "  A pasta das solucoes nao existe: $(SOLUCOES)"; exit 1; }
	@bash scripts/trilha_privada.sh "$(SOLUCOES)" $(LAB) tests/testar_trilha.py
	@rm -rf saida/solucoes; mkdir -p saida && cp -r "$(SOLUCOES)" saida/solucoes
	@$(LAB) tests/testar_cenarios.py --solucoes saida/solucoes; r=$$?; rm -rf saida/solucoes; exit $$r

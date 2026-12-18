# ✅ Checklist de quem mantém o repositório

> ⬅️ [README principal](../README.md)

Antes de publicar ou de entrar no catálogo do app.

## Os sete princípios

* [ ] **Autocontido:** não depende de nenhum outro repositório no ar.
* [ ] **100% Docker:** o aluno só precisa de Docker e `make`.
* [ ] **Windows primeiro:** o guia do WSL2 ([windows.md](windows.md)) funciona.
* [ ] **Passo a passo:** cada etapa tem roteiro, `make passo`, `make conferir` e `make gabarito`.
* [ ] **Portas em 127.0.0.1:** só a faixa 9600-9619, e só no `localhost`.
* [ ] **Versões fixas:** imagens e bibliotecas com versão travada.
* [ ] **Números exatos:** os dados são fixos; a conferência é a mesma em qualquer máquina.

## As duas regras da Fase 3

* [ ] **Nenhuma etapa passa só por subir o ambiente:** o `conferir` sempre pede um fluxo rodado e a resposta gravada.
* [ ] **Dados iguais em qualquer máquina:** pedidos de valores fixos, nada para baixar que mude.

## Os chamados

* [ ] Nenhum atalho resolve; só vale com o chamado aberto; sempre dá para desfazer.
* [ ] Cada chamado tem `chamado.md`, `cenario.py`, `modelo.py` e três dicas.
* [ ] As soluções (certa e errada) ficam **fora** do repositório, num lugar privado.

## As provas

* [ ] `make testar-trilha` passa (as 8 etapas, do zero).
* [ ] `make testar-cenarios s=PASTA` passa (cada chamado: abre, reprova, a solução conserta, a errada reprova).
* [ ] `make testar-docs` passa (links, comandos e números da documentação).

## Memória

* [ ] O laboratório cabe numa máquina de **8 GB** (estimado: ~2,5 GB de RAM em uso; ~2 GB de disco para as imagens da família).

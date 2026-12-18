#!/usr/bin/env bash
# Onde eu parei? Mostra os servicos e o placar da trilha.
set -uo pipefail
cd "$(dirname "$0")/.." && . scripts/comum.sh
if ! docker info >/dev/null 2>&1; then
  echo; echo -e "  ${R}❌${F} O Docker nao esta respondendo. Ele esta aberto? (make verificar)"; echo; exit 0
fi
echo
docker compose ps -a --format 'table {{.Name}}\t{{.Service}}\t{{.Status}}'
echo
if [ "$(saude pedido)" = healthy ] && [ "$(saude lab)" != ausente ]; then
  docker compose exec -T lab python -m liga.progresso
else
  echo -e "  Os servicos nao estao prontos. Rode ${N}make subir${F}."; echo
fi

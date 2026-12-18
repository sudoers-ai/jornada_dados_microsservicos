#!/usr/bin/env bash
# Junta, num relatorio so, tudo que o instrutor precisa. Copie e mande para ele.
set -uo pipefail
cd "$(dirname "$0")/.." && . scripts/comum.sh
linha() { echo; echo "==================== $1 ===================="; }
linha "sistema"
uname -a; docker --version 2>&1; docker compose version 2>&1
echo "memoria do Docker: $(( $(docker info --format '{{.MemTotal}}' 2>/dev/null || echo 0) / 1024 / 1024 )) MB"
linha "arquivo .env"
[ -f .env ] && cat .env || echo "(sem .env - usando os padroes)"
linha "containers"
docker ps -a --filter "name=microsservicos_" --format 'table {{.Names}}\t{{.Status}}\t{{.Ports}}'
linha "schemas e tabelas"
docker exec microsservicos_postgres psql -U sudoers -d liga -c '\dn' -c '\dt pedido.*' -c '\dt plataforma.*' 2>&1 | head -40
linha "placar (make progresso)"
docker compose exec -T lab python -m liga.progresso 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | tail -20
for c in $CONTAINERS; do
  linha "log: $c"; docker logs --tail 12 "$c" 2>&1
done

#!/usr/bin/env bash
# Espera os containers ficarem saudaveis.
set -uo pipefail
cd "$(dirname "$0")/.." && . scripts/comum.sh
LIMITE=240
for c in microsservicos_postgres microsservicos_kafka microsservicos_pedido microsservicos_pagamento microsservicos_estoque microsservicos_parceiro microsservicos_plataforma; do
  inicio=$(date +%s)
  while true; do
    e=$(docker inspect -f '{{if .State.Health}}{{.State.Health.Status}}{{else}}{{.State.Status}}{{end}}' "$c" 2>/dev/null) || e=""
    [ "${e:-ausente}" = "healthy" ] && { echo -e "\r  ${V}✅${F} $c pronto                         "; break; }
    if [ "${e:-ausente}" = "ausente" ]; then echo -e "  ${R}❌${F} o container $c nao existe. Rode: make subir"; exit 1; fi
    agora=$(date +%s)
    if [ $((agora - inicio)) -ge "$LIMITE" ]; then
      echo -e "\n  ${R}❌${F} $c nao ficou pronto em ${LIMITE}s (estado: $e)."
      echo "     Veja o motivo: docker logs $c | tail -30"; exit 1
    fi
    echo -ne "\r  ${A}⏳${F} esperando $c ... ${C}$((agora - inicio))s${F}   "; sleep 2
  done
done

#!/usr/bin/env bash
# Pecas comuns dos scripts.
V="\033[92m"; A="\033[93m"; R="\033[91m"; C="\033[90m"; N="\033[1m"; F="\033[0m"
[ -f .env ] && set -a && . ./.env && set +a
SERVICOS="postgres kafka pedido pagamento estoque parceiro plataforma lab"
CONTAINERS="microsservicos_postgres microsservicos_kafka microsservicos_pedido microsservicos_pagamento microsservicos_estoque microsservicos_parceiro microsservicos_plataforma microsservicos_lab"

saude() {
  docker inspect -f '{{if .State.Health}}{{.State.Health.Status}}{{else}}{{.State.Status}}{{end}}' "microsservicos_$1" 2>/dev/null || echo ausente
}

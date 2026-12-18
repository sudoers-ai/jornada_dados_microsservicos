#!/usr/bin/env bash
# ==========================================================================
# Confere o terreno ANTES de subir: Docker, Compose v2, portas e memoria.
# ==========================================================================
set -uo pipefail
cd "$(dirname "$0")/.." && . scripts/comum.sh
erros=0
ok()    { echo -e "  ${V}✅${F} $1"; }
aviso() { echo -e "  ${A}⚠️ ${F} $1"; }
erro()  { echo -e "  ${R}❌${F} $1"; erros=$((erros + 1)); }

echo; echo -e "${N}Conferindo o ambiente${F}"; echo
if ! command -v docker >/dev/null 2>&1; then
  erro "Docker nao encontrado. Instale: https://docs.docker.com/get-docker/"; echo; exit 1
fi
if ! docker info >/dev/null 2>&1; then
  erro "O Docker esta instalado, mas nao responde. Ele esta aberto? (no Linux: sudo systemctl start docker)"; echo; exit 1
fi
ok "Docker respondendo ($(docker --version | awk '{print $3}' | tr -d ','))"
if docker compose version >/dev/null 2>&1; then
  ok "Docker Compose v2 ($(docker compose version --short 2>/dev/null))"
else
  erro "Falta o Docker Compose v2. O comando e 'docker compose' (com espaco)."
fi

porta_ocupada() {
  local p="$1"
  if command -v ss >/dev/null 2>&1; then ss -ltn 2>/dev/null | awk '{print $4}' | grep -qE "[:.]${p}\$"
  elif command -v lsof >/dev/null 2>&1; then lsof -iTCP:"$p" -sTCP:LISTEN >/dev/null 2>&1
  else (exec 3<>"/dev/tcp/127.0.0.1/$p") >/dev/null 2>&1; fi
}
conferir_porta() {
  local nome="$1" porta="$2" container="$3" variavel="$4"
  if docker ps --format '{{.Names}}' 2>/dev/null | grep -qx "$container"; then
    ok "porta $porta ($nome) em uso pelo proprio $container - ja esta no ar"
  elif porta_ocupada "$porta"; then
    erro "porta $porta ($nome) esta ocupada por outro programa."
    echo "       Abra o arquivo .env e troque $variavel=$porta por outra (faixa 9600-9619)"
  else ok "porta $porta livre ($nome)"; fi
}
conferir_porta "pedido"     "${PORTA_PEDIDO:-9601}"     microsservicos_pedido     PORTA_PEDIDO
conferir_porta "pagamento"  "${PORTA_PAGAMENTO:-9602}"  microsservicos_pagamento  PORTA_PAGAMENTO
conferir_porta "estoque"    "${PORTA_ESTOQUE:-9603}"    microsservicos_estoque    PORTA_ESTOQUE
conferir_porta "parceiro"   "${PORTA_PARCEIRO:-9604}"   microsservicos_parceiro   PORTA_PARCEIRO
conferir_porta "plataforma" "${PORTA_PLATAFORMA:-9605}" microsservicos_plataforma PORTA_PLATAFORMA
conferir_porta "postgres"   "${PORTA_POSTGRES:-9606}"   microsservicos_postgres   PORTA_POSTGRES

mem_kb=$(docker info --format '{{.MemTotal}}' 2>/dev/null || echo 0)
mem_gb=$(( mem_kb / 1024 / 1024 / 1024 ))
if [ "$mem_gb" -ge 4 ]; then ok "memoria disponivel para o Docker: ${mem_gb} GB"
elif [ "$mem_gb" -ge 2 ]; then aviso "memoria para o Docker: ${mem_gb} GB. Funciona, mas feche programas pesados."
else aviso "memoria para o Docker abaixo de 2 GB. Aumente em Docker Desktop > Settings > Resources."; fi

echo
if [ "$erros" -gt 0 ]; then
  echo -e "${R}${erros} problema(s) acima.${F} Corrija e rode ${N}make verificar${F} de novo."; echo; exit 1
fi
echo -e "${V}Tudo certo.${F} Proximo passo: ${N}make subir${F}"; echo

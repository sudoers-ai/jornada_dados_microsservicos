#!/usr/bin/env bash
# make limpar - APAGA os containers e volumes DESTE projeto e so deles.
set -uo pipefail
cd "$(dirname "$0")/.." && . scripts/comum.sh
projeto=$(docker compose config 2>/dev/null | sed -n 's/^name: *//p' | head -1)
if [ -z "$projeto" ]; then
  echo -e "  ${R}❌${F} nao consegui ler o docker-compose.yml. O Docker esta aberto? (make verificar)"; exit 1
fi
containers=$(docker ps -a --filter "label=com.docker.compose.project=$projeto" --format '{{.Names}}' 2>/dev/null | sort)
volumes=$(docker volume ls -q --filter "label=com.docker.compose.project=$projeto" 2>/dev/null | sort)
echo
if [ -z "$containers$volumes" ]; then echo "  Nada para apagar: o ambiente deste repositorio nao existe."; echo; exit 0; fi
echo -e "${N}Vai ser APAGADO (sem volta):${F}"
for c in $containers; do printf "  container  %s\n" "$c"; done
for v in $volumes; do printf "  volume     %s\n" "$v"; done
echo; echo "  Os seus arquivos (respostas/, chamados/) continuam."
echo "  So quer encerrar? Use make derruba: ele mantem os dados."; echo
if [ "${SIM:-}" != "1" ]; then
  read -r -p "  Para confirmar, digite APAGAR: " resposta
  [ "$resposta" != "APAGAR" ] && { echo "  Nada foi apagado."; echo; exit 0; }
fi
if ! docker compose down -v; then
  echo; echo -e "  ${R}❌${F} o Docker nao conseguiu apagar tudo: leia a mensagem acima."; echo; exit 1
fi
echo; echo -e "  ${V}✅${F} ambiente apagado. Para recomecar: make subir"; echo

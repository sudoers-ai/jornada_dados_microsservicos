# -*- coding: utf-8 -*-
"""Roda o fluxo da etapa E grava a resposta certa, para voce destravar:

    make gabarito e=3

Faz o que o 'make passo' faz e, alem disso, grava respostas/eN.txt com o
numero certo. Depois, confere a etapa.
"""
import sys

from liga import acoes
from liga.conferir import conferiu
from liga.etapas import ETAPAS, nome
from liga.nucleo import C, F, R, V, gravar_resposta


def aplicar(etapa, conferir_depois=True):
    try:
        etapa = int(etapa)
        assert 1 <= etapa <= len(ETAPAS)
    except (ValueError, AssertionError):
        print("uso: make gabarito e=<1 a %d>" % len(ETAPAS))
        return False
    print("%srodando o fluxo da etapa %d (%s) ...%s" % (C, etapa, nome(etapa), F), flush=True)
    _, resposta = acoes.rodar(etapa)
    gravar_resposta(etapa, resposta)
    print("%s✅ fluxo rodado e resposta gravada em respostas/e%d.txt (%s)%s" % (V, etapa, resposta, F))
    return conferiu(etapa, silencioso=False) if conferir_depois else True


if __name__ == "__main__":
    raise SystemExit(0 if aplicar(sys.argv[1] if len(sys.argv) > 1 else "") else 1)

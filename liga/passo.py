# -*- coding: utf-8 -*-
"""Roda o fluxo de referencia de uma etapa e mostra o que aconteceu:

    make passo e=3

Deixa o ambiente no estado que a etapa pede e mostra, no fim, o numero que a
etapa pergunta. Voce grava esse numero em respostas/e3.txt (make responder
e=3 r=<valor>). Para rodar o fluxo E ja gravar a resposta: make gabarito e=3.
"""
import sys

from liga import acoes
from liga.conferir import PERGUNTA
from liga.etapas import ETAPAS, nome
from liga.nucleo import C, F, N, R, V


def rodar(etapa):
    try:
        etapa = int(etapa)
        assert 1 <= etapa <= len(ETAPAS)
    except (ValueError, AssertionError):
        print("uso: make passo e=<1 a %d>" % len(ETAPAS))
        return False
    print("%srodando o fluxo da etapa %d (%s) ...%s" % (C, etapa, nome(etapa), F), flush=True)
    obs, resposta = acoes.rodar(etapa)
    print()
    for k, v in obs.items():
        print("  %s%s%s: %s" % (N, k, F, v))
    print()
    print("  %sA pergunta:%s %s" % (N, F, PERGUNTA[etapa]))
    print("  %sO que o fluxo mostrou:%s %s" % (N, F, resposta))
    print()
    print("  Grave a sua resposta:  %smake responder e=%d r=%s%s" % (V, etapa, resposta, F))
    print("  Depois confira:        %smake conferir e=%d%s" % (V, etapa, F))
    print()
    return True


if __name__ == "__main__":
    raise SystemExit(0 if rodar(sys.argv[1] if len(sys.argv) > 1 else "") else 1)

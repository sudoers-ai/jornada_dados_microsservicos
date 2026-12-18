# -*- coding: utf-8 -*-
"""Grava a sua resposta de uma etapa:  make responder e=3 r=3"""
import sys

from liga.etapas import ETAPAS
from liga.nucleo import F, R, V, gravar_resposta


def main(argv):
    try:
        etapa = int(argv[0])
        assert 1 <= etapa <= len(ETAPAS)
    except (IndexError, ValueError, AssertionError):
        print("uso: make responder e=<1 a %d> r=<valor>" % len(ETAPAS))
        return 2
    if len(argv) < 2 or argv[1] == "":
        print("%s❌ falta a resposta.%s uso: make responder e=%s r=<valor>" % (R, F, etapa))
        return 2
    gravar_resposta(etapa, argv[1])
    print("%s✅ resposta da etapa %d gravada: %s%s" % (V, etapa, argv[1], F))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

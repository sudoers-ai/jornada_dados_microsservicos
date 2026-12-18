# -*- coding: utf-8 -*-
"""O seu placar na trilha:  make progresso"""
from liga.conferir import conferiu
from liga.etapas import ETAPAS
from liga.nucleo import A, C, F, N, V


def progresso():
    print()
    print("%sO seu placar%s  %s(as etapas 1 e 2 sao extras: nao contam na nota)%s" % (N, F, C, F))
    print()
    feitas = contam_feitas = 0
    total_contam = sum(1 for _, _, _, c in ETAPAS if c)
    for n, nm, _, conta in ETAPAS:
        ok = conferiu(n)
        marca = "" if conta else " %s(extra)%s" % (C, F)
        if ok:
            feitas += 1
            contam_feitas += 1 if conta else 0
            estado = "%s✅ concluida%s" % (V, F)
        else:
            estado = "%s⏳ a fazer%s" % (C, F)
        print("  Etapa %d  %-28s %s%s" % (n, nm, estado, marca))
    print()
    print("  %s  %d de %d etapas que contam" % ("█" * contam_feitas + "░" * (total_contam - contam_feitas),
          contam_feitas, total_contam))
    if feitas == len(ETAPAS):
        print("  %s🏁 Trilha completa. Siga para os chamados: make cenarios%s" % (V, F))
    print()


if __name__ == "__main__":
    progresso()

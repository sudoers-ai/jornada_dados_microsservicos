# -*- coding: utf-8 -*-
"""A trilha: numero, nome, pasta do roteiro e se CONTA na nota.

As etapas 1 e 2 montam e reproduzem o problema (o acoplamento sincrono): sao
EXTRAS, nao contam na nota, mas abrem o caminho. As etapas 3 a 8 constroem as
solucoes (assincrono, webhooks, idempotencia, versao de esquema, resiliencia
e outbox) e CONTAM na nota.
"""
ETAPAS = [
    (1, "Os limites",                 "01_os_limites",            False),
    (2, "A cascata",                  "02_a_cascata",             False),
    (3, "Assíncrono",                 "03_assincrono",            True),
    (4, "Webhooks assinados",         "04_webhooks",              True),
    (5, "Duplicado e fora de ordem",  "05_idempotencia",          True),
    (6, "Versão de esquema",          "06_versao_de_esquema",     True),
    (7, "Resiliência",                "07_resiliencia",           True),
    (8, "Do serviço ao dado",         "08_do_servico_ao_dado",    True),
]
CONTAM = [n for n, _, _, conta in ETAPAS if conta]


def nome(n):
    return ETAPAS[n - 1][1]


def pasta(n):
    return "trilha/%s" % ETAPAS[n - 1][2]


def conta(n):
    return ETAPAS[n - 1][3]

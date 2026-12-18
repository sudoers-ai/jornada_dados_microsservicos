# -*- coding: utf-8 -*-
"""Assinatura dos webhooks (HMAC-SHA256).

O parceiro so confia num aviso que venha com a assinatura certa: a prova de
que foi a Liga quem mandou, e de que ninguem mexeu no caminho. Sem o segredo,
nao da para forjar a assinatura.
"""
import hashlib
import hmac
import os

SEGREDO = os.getenv("WEBHOOK_SEGREDO", "segredo-da-liga").encode("utf-8")


def assinar(corpo, segredo=None):
    chave = (segredo.encode("utf-8") if isinstance(segredo, str) else segredo) or SEGREDO
    return hmac.new(chave, corpo if isinstance(corpo, bytes) else corpo.encode("utf-8"),
                    hashlib.sha256).hexdigest()


def confere(corpo, assinatura):
    esperada = assinar(corpo)
    # compare_digest: comparacao em tempo constante, nao vaza o segredo
    return hmac.compare_digest(esperada, assinatura or "")

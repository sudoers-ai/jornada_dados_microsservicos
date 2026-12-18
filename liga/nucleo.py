# -*- coding: utf-8 -*-
"""Pecas comuns do motor: cores, caminhos e a resposta que o aluno grava."""
import os

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESPOSTAS = os.path.join(RAIZ, "respostas")

V, A, R, C, N, F = "\033[92m", "\033[93m", "\033[91m", "\033[90m", "\033[1m", "\033[0m"

PEDIDO = os.getenv("PEDIDO_URL", "http://pedido:8000")
PAGAMENTO = os.getenv("PAGAMENTO_URL", "http://pagamento:8000")
ESTOQUE = os.getenv("ESTOQUE_URL", "http://estoque:8000")
PARCEIRO = os.getenv("PARCEIRO_URL", "http://parceiro:8000")
PLATAFORMA = os.getenv("PLATAFORMA_URL", "http://plataforma:8000")


def caminho_resposta(etapa):
    return os.path.join(RESPOSTAS, "e%d.txt" % etapa)


def ler_resposta(etapa):
    try:
        with open(caminho_resposta(etapa), encoding="utf-8") as f:
            return f.read().strip()
    except OSError:
        return None


def gravar_resposta(etapa, valor):
    os.makedirs(RESPOSTAS, exist_ok=True)
    with open(caminho_resposta(etapa), "w", encoding="utf-8") as f:
        f.write(str(valor) + "\n")

# -*- coding: utf-8 -*-
"""
A recusa de um chamado (falta um pré-requisito), pelo mesmo caminho do aluno:
python -m liga.cenarios. O aluno lê o motivo inteiro e mais nada; erro de
verdade continua com a mensagem do ambiente. Sem Docker e sem pacotes extras:
um chamado de mentira numa cópia do liga/cenarios.py.

    python3 tests/test_recusa.py
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANSI = re.compile(r"\x1b\[[0-9;]*m")
MOTIVO = "falta a primeira linha do motivo.\nRode antes: a segunda linha do motivo"

CENARIO = '''from liga.cenarios import Recusa


def abrir():
    raise %s


def conferir(aberto_em):
    raise %s
'''


def gravar(pasta, nome, texto):
    with open(os.path.join(pasta, nome), "w", encoding="utf-8") as fh:
        fh.write(texto)


def rodar(pasta, comando, erro):
    gravar(pasta, "cenarios/j1/cenario.py", CENARIO % (erro, erro))
    p = subprocess.run([sys.executable, "-m", "liga.cenarios", comando, "j1"], cwd=pasta,
                       env=dict(os.environ, PYTHONPATH=pasta, PYTHONIOENCODING="utf-8"),
                       capture_output=True, encoding="utf-8")
    assert not p.stderr, p.stderr
    return p.returncode, ANSI.sub("", p.stdout)


with tempfile.TemporaryDirectory() as pasta:
    os.makedirs(os.path.join(pasta, "liga"))
    os.makedirs(os.path.join(pasta, "cenarios", "j1"))
    shutil.copy(os.path.join(RAIZ, "liga", "cenarios.py"), os.path.join(pasta, "liga"))
    # o liga/ de mentira evita carregar o ambiente inteiro
    gravar(pasta, "liga/__init__.py", "")
    gravar(pasta, "liga/nucleo.py", "RAIZ = %r\nV = A = R = C = N = F = ''\n" % pasta)
    gravar(pasta, "cenarios/j1/chamado.md", "# Chamado de mentira\n\n**De:** teste\n")

    codigo, saida = rodar(pasta, "abrir", "Recusa(%r)" % MOTIVO)
    assert codigo == 1 and saida == "❌ %s\n" % MOTIVO, "a recusa no abrir saiu assim:\n" + saida

    codigo, saida = rodar(pasta, "abrir", "RuntimeError('conexão recusada')")
    assert codigo == 1 and "Nao consegui criar o chamado j1: conexão recusada" in saida, saida
    assert "make status" in saida, saida

    gravar(pasta, ".cenarios.json", '{"abertos": {"j1": "2026-01-01T00:00:00"}}')
    codigo, saida = rodar(pasta, "conferir", "Recusa(%r)" % MOTIVO)
    assert codigo == 1 and MOTIVO in saida and "nao consegui conferir" not in saida, saida

print("OK chamados: a recusa mostra o motivo inteiro; erro de verdade avisa do ambiente")

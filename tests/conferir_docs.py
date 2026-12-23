# -*- coding: utf-8 -*-
"""
Confere a documentacao, sem Docker:

    make testar-docs

  1. todo link relativo citado nos .md existe;
  2. todo `make <alvo>` citado existe no Makefile, e todo e=N e uma etapa;
  3. todo arquivo `pasta/arquivo.ext` citado em codigo no texto existe;
  4. a trilha tem uma pasta por etapa, e cada roteiro cita 'make conferir e=N';
  5. o numero em '<!-- resposta: N -->' de cada roteiro bate com liga/conferir.py.
"""
import os
import re
import sys
from urllib.parse import urlparse

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V, R, F = "\033[92m", "\033[91m", "\033[0m"
erros, n_links, n_make, n_num = [], 0, 0, 0


def ler(rel):
    with open(os.path.join(RAIZ, rel), encoding="utf-8") as f:
        return f.read()


def arquivos(ext):
    for base, _, nomes in os.walk(RAIZ):
        if "/.git" in base or "/saida" in base or "/chamados" in base:
            continue
        for n in nomes:
            if n.endswith(ext):
                yield os.path.relpath(os.path.join(base, n), RAIZ)


# alvos do Makefile (e do liga.mk incluido: instalar, atualizar, etc.)
_mkfiles = ["Makefile"] + [f for f in ("liga.mk",) if os.path.isfile(os.path.join(RAIZ, f))]
alvos = set()
for _mk in _mkfiles:
    alvos |= set(re.findall(r"^([a-zA-Z0-9_-]+):", ler(_mk), re.M))
# etapas: as pastas da trilha
pastas_trilha = sorted(d for d in os.listdir(os.path.join(RAIZ, "trilha"))
                       if os.path.isdir(os.path.join(RAIZ, "trilha", d)))
n_etapas = len(pastas_trilha)
# ESPERADO de liga/conferir.py
bloco = re.search(r"ESPERADO = \{([^}]*)\}", ler("liga/conferir.py")).group(1)
ESPERADO = {int(k): int(v) for k, v in re.findall(r"(\d+):\s*(\d+)", bloco)}

for arq in arquivos(".md"):
    texto = ler(arq)
    pasta = os.path.dirname(arq)
    for rotulo, destino in re.findall(r"\[([^\]]+)\]\(([^)]+)\)", texto):
        if urlparse(destino).scheme in ("http", "https", "mailto"):
            continue
        n_links += 1
        caminho = destino.split("#")[0]
        if not caminho:
            continue
        alvo = os.path.normpath(os.path.join(pasta, caminho))
        if not os.path.exists(os.path.join(RAIZ, alvo)):
            erros.append("%s: link quebrado -> %s" % (arq, destino))
    for alvo, resto in re.findall(r"\bmake ([a-z][a-z0-9_-]*)([^\n`|]*)", texto):
        n_make += 1
        if alvo not in alvos:
            erros.append("%s: `make %s` nao existe" % (arq, alvo))
        for e in re.findall(r"\be=(\d+)", resto):
            if not 1 <= int(e) <= n_etapas:
                erros.append("%s: etapa %s nao existe" % (arq, e))
    for c in re.findall(r"`((?:servicos|liga|tests|scripts|docs|trilha|cenarios)/[\w./-]+\.\w+)`", texto):
        if not os.path.exists(os.path.join(RAIZ, c)):
            erros.append("%s: arquivo citado nao existe -> %s" % (arq, c))

# a trilha: uma pasta por etapa, cada uma com README e a prova
for d in pastas_trilha:
    readme = os.path.join("trilha", d, "README.md")
    if not os.path.exists(os.path.join(RAIZ, readme)):
        erros.append("falta %s" % readme)
        continue
    texto = ler(readme)
    n = int(d[:2])
    if "make conferir e=%d" % n not in texto:
        erros.append("%s: nao cita 'make conferir e=%d'" % (readme, n))
    m = re.search(r"<!-- resposta: (\d+) -->", texto)
    if not m:
        erros.append("%s: falta o marcador <!-- resposta: N -->" % readme)
    else:
        n_num += 1
        if int(m.group(1)) != ESPERADO.get(n):
            erros.append("%s: resposta %s, mas liga/conferir.py espera %s" % (readme, m.group(1), ESPERADO.get(n)))

# o gabarito da trilha fica so no repositorio privado de provas -----------
for _raiz, _pastas, _nomes in os.walk(RAIZ):
    _pastas[:] = [p for p in _pastas
                  if p not in {".git", "__pycache__", "saida", "chamados", "node_modules", ".ipynb_checkpoints"}]
    for _n in _nomes:
        _rel = os.path.relpath(os.path.join(_raiz, _n), RAIZ)
        if any(p.startswith("gabarito") for p in _rel.split(os.sep)):
            erros.append("%s: o gabarito fica so no repositorio privado de provas" % _rel)
        elif _n == "Makefile" or _n.endswith((".py", ".sh", ".md", ".txt", ".ipynb", ".yml", ".mk")):
            with open(os.path.join(_raiz, _n), encoding="utf-8", errors="replace") as _fh:
                if re.search(r"make +gabarit[o]", _fh.read()):
                    erros.append("%s: ainda oferece o atalho de gabarito" % _rel)
with open(os.path.join(RAIZ, "Makefile"), encoding="utf-8") as _fh:
    if re.search(r"^gabarit[o][\w-]*:", _fh.read(), re.M):
        erros.append("Makefile: o alvo de gabarito voltou ao curso")

print("links: %d   comandos make: %d   respostas: %d   etapas: %d" % (n_links, n_make, n_num, n_etapas))
for e in erros:
    print("%s❌%s %s" % (R, F, e))
if erros:
    sys.exit(1)
print("%s✅ Documentacao consistente.%s" % (V, F))

# -*- coding: utf-8 -*-
"""
Os chamados do dia a dia: um problema de verdade, criado no seu ambiente.

    make cenario c=j1     abre o chamado j1 (cria o problema e mostra o pedido)
    make dica c=j1        a proxima dica (sao 3: onde olhar, o que esta errado, como resolver)
    make conferir c=j1    resolveu? sem estragar o resto?
    make cenarios         os chamados: abertos, resolvidos e as dicas vistas
    make cenario c=0      desfaz os chamados abertos (os seus arquivos ficam)

Cada chamado e uma pasta em cenarios/<c>/:

    chamado.md            o pedido: "# Titulo" e "**De:** quem pediu"
    dica1.md a dica3.md   as dicas
    modelo.py             o arquivo do aluno, com o defeito: vira chamados/<c>.py
    cenario.py            abrir(), desfazer() e conferir(aberto_em). O conferir
                          devolve [(ok, texto)]: o que precisa estar certo.
                          Recusa("...") quando falta um pre-requisito.

O repositorio nao sabe de tokens: o relogio e os tokens de conhecimento sao do app (Jornada).
O estado fica em .cenarios.json (fora do git).
"""
import datetime
import importlib.util
import json
import os
import re
import shutil
import sys

from liga.nucleo import RAIZ, V, A, R, C, N, F

PASTA = os.path.join(RAIZ, "cenarios")
TRABALHO = os.path.join(RAIZ, "chamados")
ESTADO = os.path.join(RAIZ, ".cenarios.json")
ORDEM = ["j1", "j2", "j3", "p1", "p2", "p3", "s1", "s2", "s3"]
NIVEIS = [("j", "🟢 Júnior"), ("p", "🟡 Pleno"), ("s", "🔴 Sênior")]
DICAS = 3


class Recusa(Exception):
    """Falta um pre-requisito: a mensagem diz o que fazer."""


def existentes():
    return [c for c in ORDEM if os.path.isfile(os.path.join(PASTA, c, "chamado.md"))]


def ler(c, nome):
    with open(os.path.join(PASTA, c, nome), encoding="utf-8") as f:
        return f.read()


def titulo(c):
    return next((l[2:].strip() for l in ler(c, "chamado.md").splitlines() if l.startswith("# ")), c)


def modulo(c):
    spec = importlib.util.spec_from_file_location("cenario_" + c, os.path.join(PASTA, c, "cenario.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def para_terminal(md):
    linhas = []
    for l in md.strip().splitlines():
        if re.match(r"^\s*<!--.*-->\s*$", l):  # marcador HTML (ex.: dos videos): so o GitHub mostra
            continue
        if l.startswith("# "):
            l = N + l[2:].strip() + F
        elif l.startswith("## "):
            l = N + l[3:].strip() + F
        elif l.startswith(">"):
            l = C + "│" + F + l[1:]
        l = re.sub(r"\*\*(.+?)\*\*", N + r"\1" + F, l)
        l = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", l)
        linhas.append("  " + l.replace(chr(96), ""))
    return "\n".join(linhas)


def estado():
    try:
        with open(ESTADO, encoding="utf-8") as f:
            e = json.load(f)
    except (OSError, ValueError):
        e = {}
    for k in ("abertos", "resolvidos", "dicas"):
        e.setdefault(k, {})
    return e


def gravar(e):
    with open(ESTADO, "w", encoding="utf-8") as f:
        json.dump(e, f, ensure_ascii=False, indent=2)
        f.write("\n")


def agora():
    return datetime.datetime.now().replace(microsecond=0).isoformat()


def erro_curto(e):
    return (str(e).strip().splitlines() or [repr(e)])[-1][:200]


def desconhecido(c):
    print("%s❌ Chamado desconhecido: %s.%s Os que existem: %s" % (R, c, F, ", ".join(existentes()) or "nenhum"))
    return 1


def abrir(c):
    e = estado()
    if c == "0":
        if not e["abertos"]:
            print("  Nenhum chamado aberto. Para ver todos: make cenarios")
            return 0
        for x in list(e["abertos"]):
            modulo(x).desfazer()
        print("%s✅ Desfeito(s): %s.%s Os seus arquivos em chamados/ continuam la." % (V, ", ".join(e["abertos"]), F))
        e["abertos"] = {}
        gravar(e)
        return 0
    if c not in existentes():
        return desconhecido(c)
    m = modulo(c)
    try:
        m.abrir()
    except Recusa as erro:
        print("%s❌ %s%s" % (R, erro, F))
        return 1
    except Exception as erro:                      # noqa: BLE001
        print("%s❌ Nao consegui criar o chamado %s:%s %s" % (R, c, F, erro_curto(erro)))
        print("   O ambiente esta no ar? Veja com: make status")
        return 1
    guardado = None
    if os.path.isfile(os.path.join(PASTA, c, "modelo.py")):
        os.makedirs(TRABALHO, exist_ok=True)
        destino = os.path.join(TRABALHO, c + ".py")
        original = ler(c, "modelo.py")
        if os.path.isfile(destino):
            with open(destino, encoding="utf-8") as f:
                if f.read() != original:
                    guardado = os.path.join(TRABALHO, c + ".anterior.py")
                    shutil.copyfile(destino, guardado)
        with open(destino, "w", encoding="utf-8") as f:
            f.write(original)
    e["abertos"][c] = agora()
    e["resolvidos"].pop(c, None)
    gravar(e)
    print()
    print(para_terminal(ler(c, "chamado.md")))
    print()
    if os.path.isfile(os.path.join(PASTA, c, "modelo.py")):
        print("  %s📂 O seu arquivo:%s chamados/%s.py" % (N, F, c))
        if guardado:
            print("  %s   A versao que voce tinha ficou em chamados/%s.anterior.py%s" % (C, c, F))
        print("  %s▶️  Rodar:%s         make rodar f=chamados/%s.py" % (N, F, c))
    print("  %s✅ Conferir:%s      make conferir c=%s" % (N, F, c))
    print("  %s💡 Travou?%s        make dica c=%s" % (N, F, c))
    print()
    print("%s✅ Chamado %s aberto.%s" % (V, c, F))
    return 0


def dica(c):
    if c not in existentes():
        return desconhecido(c)
    e = estado()
    if c not in e["abertos"] and c not in e["resolvidos"]:
        print("%s❌ Abra o chamado primeiro:%s make cenario c=%s" % (R, F, c))
        return 1
    vistas = int(e["dicas"].get(c) or 0)
    if vistas >= DICAS:
        print("  Voce ja viu as %d dicas. Aqui estao de novo:\n" % DICAS)
        for n in range(1, DICAS + 1):
            print(para_terminal(ler(c, "dica%d.md" % n)) + "\n")
        return 0
    n = vistas + 1
    print()
    print(para_terminal(ler(c, "dica%d.md" % n)))
    print()
    e["dicas"][c] = n
    gravar(e)
    resto = DICAS - n
    print("  %s(dica %d de %d%s)%s" % (C, n, DICAS, "; a proxima: make dica c=%s" % c if resto else "", F))
    return 0


def listar():
    e = estado()
    tem = existentes()
    print()
    print("  %sChamados do dia a dia%s  %s(abra um com: make cenario c=j1)%s" % (N, F, C, F))
    for letra, nome in NIVEIS:
        deste = [c for c in tem if c[0] == letra]
        print()
        if not deste:
            print("  %s  %s(ainda nao chegaram)%s" % (nome, C, F))
            continue
        print("  " + nome)
        for c in deste:
            if c in e["resolvidos"]:
                situacao = V + "✅ resolvido" + F
            elif c in e["abertos"]:
                situacao = A + "⏳ aberto" + F
            else:
                situacao = C + "—" + F
            d = int(e["dicas"].get(c) or 0)
            dicas = (" · %d dica%s" % (d, "s" if d > 1 else "")) if d else ""
            print("    %s  %-58s %s%s" % (c, titulo(c)[:58], situacao, dicas))
    print()
    return 0


def conferir(c):
    if c not in existentes():
        return desconhecido(c)
    e = estado()
    if c not in e["abertos"]:
        print("%s❌ O chamado %s nao esta aberto. Abra com: make cenario c=%s%s" % (R, c, c, F))
        return 1
    print()
    print("  %s%s%s — %s" % (N, c, F, titulo(c)))
    try:
        linhas = modulo(c).conferir(datetime.datetime.fromisoformat(e["abertos"][c]))
    except Recusa as erro:
        linhas = [(False, str(erro))]
    except Exception as erro:                      # noqa: BLE001
        linhas = [(False, "nao consegui conferir: %s" % erro_curto(erro))]
    falhas = []
    for ok, texto in linhas:
        print("  %s %s" % (V + "✅" + F if ok else R + "❌" + F, texto))
        if not ok:
            falhas.append(texto)
    print()
    if falhas:
        print("%s❌ Ainda nao: %s%s" % (R, falhas[0], F))
        return 1
    e["resolvidos"][c] = agora()
    gravar(e)
    print("%s✅ Chamado %s resolvido.%s" % (V, c, F))
    return 0


def main(args):
    if args[:1] == ["listar"]:
        return listar()
    if len(args) != 2 or args[0] not in ("abrir", "dica", "conferir"):
        print("uso: python -m liga.cenarios abrir|dica|conferir <c>   |   python -m liga.cenarios listar")
        return 2
    comando, c = args[0], args[1].strip().lower()
    return {"abrir": abrir, "dica": dica, "conferir": conferir}[comando](c)


if __name__ == "__main__":
    # com python -m este arquivo é o __main__: chama o main do liga.cenarios, o mesmo
    # que os cenários importam, para a Recusa deles cair no "except Recusa"
    from liga import cenarios
    sys.exit(cenarios.main(sys.argv[1:]))

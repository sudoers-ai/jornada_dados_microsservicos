# -*- coding: utf-8 -*-
"""
Introspeccao do MOMENTO que o laboratorio carregou:

    python -m liga.momento qual        imprime o nome do momento
    python -m liga.momento conferir    confere que o catalogo e os clientes batem

O momento vem imutavel da imagem so-de-dados liga-dados, montada em /momento.
Os servicos so LEEM o catalogo e os clientes; nunca alteram uma linha.
O liga.mk usa esta saida em liga-momento-instalado / conferir-momento.
"""
import hashlib
import json
import os
import sys

from gerador import extensao_microsservicos as ext

MOMENTO = os.getenv("MOMENTO", "v1-padrao-2026-09")


def qual():
    print(MOMENTO)
    return 0


def _sha256(caminho):
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        for bloco in iter(lambda: f.read(65536), b""):
            h.update(bloco)
    return h.hexdigest()


def _sha_esperado(meta, arquivo):
    for chave in ("arquivos", "tabelas", "files", "sha256"):
        v = meta.get(chave)
        if isinstance(v, dict):
            for nome, info in v.items():
                if arquivo in nome and "universo" not in nome:
                    return info if isinstance(info, str) else info.get("sha256")
    return None


def conferir():
    d = ext.diretorio_momento(MOMENTO)
    if not d:
        print("❌ momento '%s' nao encontrado: make instalar" % MOMENTO)
        return 1
    produtos = ext.catalogo(MOMENTO)
    clientes = ext.clientes(MOMENTO)
    if len(produtos) != 200:
        print("❌ o momento tem %d produtos; o esperado sao 200" % len(produtos))
        return 1
    if len(clientes) != 500:
        print("❌ o momento tem %d clientes; o esperado sao 500" % len(clientes))
        return 1
    mj = os.path.join(d, "MOMENTO.json")
    if os.path.isfile(mj):
        try:
            meta = json.load(open(mj, encoding="utf-8"))
        except ValueError:
            meta = {}
        for arquivo in ("produtos.csv", "pessoas.csv"):
            esperado = _sha_esperado(meta, arquivo)
            caminho = os.path.join(d, arquivo)
            if esperado and os.path.isfile(caminho) and _sha256(caminho) != esperado:
                print("❌ o %s nao bate com o MOMENTO.json (banco de outro momento?)" % arquivo)
                print("   rode: make restaurar-momento")
                return 1
    print("✅ momento %s: 200 produtos, 500 clientes, integro" % MOMENTO)
    return 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "qual"
    raise SystemExit({"qual": qual, "conferir": conferir}.get(cmd, qual)())

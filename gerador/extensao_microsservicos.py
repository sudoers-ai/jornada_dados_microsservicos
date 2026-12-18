# -*- coding: utf-8 -*-
"""
Extensao da disciplina de Microsservicos sobre o MOMENTO da Liga.

Esta disciplina NAO tem um conjunto de dados proprio: sao os servicos que
criam os pedidos. O que passa a vir do MOMENTO congelado da Liga (semente 42,
universo canonico) e o CATALOGO de produtos e os CLIENTES que esses pedidos
usam -- em vez dos nomes inventados de antes. Os 200 produtos e os 500 clientes
vem imutaveis na imagem so-de-dados liga-dados, montada como volume em /momento.

Esta extensao NAO altera nenhuma linha do momento: ela so LE o catalogo e os
clientes e ACRESCENTA o que e proprio da disciplina e nao existe no momento:

  - um SKU por produto ("SKU-0001"..."SKU-0200"), derivado do id do catalogo
    (o momento identifica o produto por id/descricao; os servicos usam SKU);
  - um recorte pequeno e fixo (CATALOGO e CLIENTES do curso) para os pedidos
    da trilha e dos chamados caberem no laboratorio e serem os mesmos em
    qualquer maquina.

Tudo deterministico e so com a biblioteca padrao: o laboratorio nao instala
nada. A semente das escolhas proprias da disciplina e derivada de 42.
"""
import csv
import glob
import os

MOMENTO_PADRAO = os.getenv("MOMENTO", "v1-padrao-2026-09")
SEMENTE_EXT = 42          # semente propria da extensao (derivada do universo)

# quantos itens do catalogo e quantos clientes o curso usa nos pedidos de
# exemplo (um recorte pequeno e fixo do momento; os numeros da trilha nao
# dependem de quais produtos sao, so de quantos e dos valores do fluxo).
N_CATALOGO_CURSO = 8
N_CLIENTES_CURSO = 20

# As 12 categorias do universo da Liga (reserva, caso categorias.csv falte).
CATEGORIAS = {
    1: "Eletronicos", 2: "Vestuario", 3: "Livros", 4: "Alimentos",
    5: "Moveis", 6: "Informatica", 7: "Beleza", 8: "Esportes",
    9: "Brinquedos", 10: "Ferramentas", 11: "Automotivo", 12: "Pet",
}


def sku(id_produto):
    """O SKU que os servicos usam para um produto do momento (deterministico)."""
    return "SKU-%04d" % int(id_produto)


def diretorio_momento(momento=None, raiz_env="LIGA_MOMENTO_DIR"):
    """Onde estao os arquivos do momento, na ordem de preferencia. O momento
    vem da imagem liga-dados, montada como volume em /momento."""
    momento = momento or MOMENTO_PADRAO
    candidatos = []
    env = os.getenv(raiz_env)
    if env:
        candidatos += [os.path.join(env, momento), env]
    candidatos += [os.path.join("/momento", momento), os.path.join("/opt/liga/momentos", momento)]
    for d in candidatos:
        if os.path.isdir(d) and os.path.isfile(os.path.join(d, "produtos.csv")):
            return d
    for base in ("/momento", "/opt/liga/momentos", env):
        if base and os.path.isdir(base):
            subs = [p for p in glob.glob(os.path.join(base, "*")) if os.path.isdir(p)]
            if len(subs) == 1 and os.path.isfile(os.path.join(subs[0], "produtos.csv")):
                return subs[0]
    return None


def _dir_ou_erro(momento):
    d = diretorio_momento(momento)
    if not d:
        raise FileNotFoundError(
            "nao encontrei o momento '%s'. Rode: make instalar  "
            "(ou aponte LIGA_MOMENTO_DIR para a pasta com produtos.csv)" % (momento or MOMENTO_PADRAO))
    return d


def _categorias(d):
    caminho = os.path.join(d, "categorias.csv")
    mapa = {}
    if os.path.isfile(caminho):
        with open(caminho, encoding="utf-8") as f:
            for campos in csv.reader(f):
                if len(campos) >= 2:
                    mapa[int(campos[0])] = campos[1]
    return mapa or dict(CATEGORIAS)


def catalogo(momento=None):
    """Os 200 produtos do momento, com o SKU do curso. Ordenado por id.
    Cada item: {id, sku, id_categoria, categoria, descricao, valor_unit}."""
    d = _dir_ou_erro(momento)
    cats = _categorias(d)
    produtos = []
    with open(os.path.join(d, "produtos.csv"), encoding="utf-8") as f:
        for campos in csv.reader(f):
            if len(campos) < 4:
                continue
            pid, cid, descricao, valor = int(campos[0]), int(campos[1]), campos[2], campos[3]
            produtos.append({
                "id": pid, "sku": sku(pid), "id_categoria": cid,
                "categoria": cats.get(cid, CATEGORIAS.get(cid, str(cid))),
                "descricao": descricao, "valor_unit": float(valor),
            })
    produtos.sort(key=lambda p: p["id"])
    return produtos


def clientes(momento=None):
    """Os 500 clientes do momento. Ordenado por id. Cada item: {id, nome}."""
    d = _dir_ou_erro(momento)
    linhas = []
    with open(os.path.join(d, "pessoas.csv"), encoding="utf-8") as f:
        for campos in csv.reader(f):
            if len(campos) < 2:
                continue
            linhas.append({"id": int(campos[0]), "nome": campos[1]})
    linhas.sort(key=lambda c: c["id"])
    return linhas


def catalogo_curso(momento=None):
    """O recorte pequeno e fixo do catalogo que a trilha e os chamados usam
    (os N_CATALOGO_CURSO primeiros produtos do momento, por id)."""
    return catalogo(momento)[:N_CATALOGO_CURSO]


def clientes_curso(momento=None):
    """Os clientes que fazem os pedidos de exemplo (os N_CLIENTES_CURSO
    primeiros do momento, por id)."""
    return clientes(momento)[:N_CLIENTES_CURSO]

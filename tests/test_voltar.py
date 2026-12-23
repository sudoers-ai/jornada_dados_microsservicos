# -*- coding: utf-8 -*-
"""
Parar o ambiente e voltar outro dia nao perde evento: o que esta na fila do Kafka
e ainda nao foi cobrado tem de ficar num volume com nome, que o make derruba
mantem (o make limpar apaga). Sem isso o pedido fica «recebido» para sempre, porque
a outbox ja o deu como enviado. Roda sem Docker e sem pacotes extras.

    python3 tests/test_voltar.py
"""
import os
import re

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    with open(os.path.join(RAIZ, "docker-compose.yml"), encoding="utf-8") as f:
        compose = f.read()
    kafka = re.search(r"^  kafka:\n(.*?)(?=^  \w|^\w)", compose, re.M | re.S).group(1)
    com_nome = re.findall(r"^  (\w+):", re.search(r"^volumes:\n(.*)", compose, re.M | re.S).group(1), re.M)
    pasta = re.search(r"^\s+KAFKA_LOG_DIRS: (\S+)", kafka, re.M)
    guardadas = [destino for nome, destino in re.findall(r"^\s+- (\w+):(/\S+)", kafka, re.M) if nome in com_nome]
    if not pasta or pasta.group(1) not in guardadas:
        print("❌ a fila do Kafka nao esta num volume com nome: o make derruba perde os eventos")
        return 1
    print("✅ parar e voltar mantem os eventos que estavam na fila")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

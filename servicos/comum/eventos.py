# -*- coding: utf-8 -*-
"""O cliente Kafka: publicar e consumir eventos.

Um no so (KRaft). Os topicos:
  pagamentos          pedido  -> pagamento   (pedido recebido, cobre)
  concluidos          pagamento -> pedido    (pagamento aprovado)
  plataforma-eventos  pedido  -> plataforma  (evento de negocio para o lake)
"""
import json
import os

from confluent_kafka import Consumer, Producer

BROKER = os.getenv("KAFKA_BROKER", "kafka:9092")

PAGAMENTOS = "pagamentos"
CONCLUIDOS = "concluidos"
PLATAFORMA = "plataforma-eventos"

_PRODUTOR = None


def produtor():
    global _PRODUTOR
    if _PRODUTOR is None:
        _PRODUTOR = Producer({"bootstrap.servers": BROKER, "enable.idempotence": True})
    return _PRODUTOR


def publicar(topico, chave, valor):
    p = produtor()
    p.produce(topico, key=str(chave), value=json.dumps(valor).encode("utf-8"))
    p.flush(10)


def consumidor(grupo, topicos):
    c = Consumer({
        "bootstrap.servers": BROKER,
        "group.id": grupo,
        "auto.offset.reset": "earliest",
        "enable.auto.commit": False,
    })
    c.subscribe(topicos if isinstance(topicos, list) else [topicos])
    return c


def ler(msg):
    return json.loads(msg.value().decode("utf-8"))

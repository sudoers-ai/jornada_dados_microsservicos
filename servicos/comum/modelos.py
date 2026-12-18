# -*- coding: utf-8 -*-
"""Os contratos de API (Pydantic). Sao o OpenAPI de cada servico: o que
entra, o que sai, e o que e recusado com 422 antes de tocar no banco."""
from typing import List, Optional

from pydantic import BaseModel, Field


class Item(BaseModel):
    sku: str
    quantidade: int = Field(gt=0)


class NovoPedido(BaseModel):
    pedido_id: str
    valor_total: float = Field(gt=0)
    itens: List[Item] = Field(min_length=1)
    cupom: Optional[str] = None            # campo novo (etapa 6): opcional, compativel
    cliente_id: Optional[int] = None       # o cliente do pedido, do catalogo da Liga (momento)


class Cobranca(BaseModel):
    pedido_id: str
    valor: float = Field(gt=0)


class Reserva(BaseModel):
    pedido_id: str
    itens: List[Item] = Field(min_length=1)


class Aviso(BaseModel):
    pedido_id: str
    status: str
    valor_total: float

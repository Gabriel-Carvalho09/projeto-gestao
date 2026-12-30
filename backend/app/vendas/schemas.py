from datetime import date, datetime
from decimal import Decimal

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ItemVendaCreate(BaseModel):
    nome_produto: str = Field(min_length=1, max_length=160)
    marca: str = Field(min_length=1, max_length=100)
    quantidade: int = Field(gt=0)
    custo_unitario: Decimal = Field(ge=0, max_digits=12, decimal_places=2)
    preco_unitario: Decimal = Field(ge=0, max_digits=12, decimal_places=2)

    @field_validator("nome_produto", "marca")
    @classmethod
    def limpar_texto(cls, value: str) -> str:
        value = " ".join(value.split())
        if not value:
            raise ValueError("Informe o nome do produto e a marca.")
        return value


class VendaCreate(BaseModel):
    cliente_id: int = Field(gt=0)
    data_venda: date
    vencimento: date | None = None
    desconto_total: Decimal = Field(default=Decimal("0.00"), ge=0, max_digits=12, decimal_places=2)
    tipo_desconto: Literal["valor", "percentual"] = "valor"
    observacoes: str | None = Field(default=None, max_length=2000)
    itens: list[ItemVendaCreate] = Field(min_length=1)


class ItemVendaRead(ItemVendaCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int


class VendaRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    cliente_id: int
    data_venda: date
    vencimento: date | None
    desconto_total: Decimal
    tipo_desconto: Literal["valor", "percentual"]
    valor_total: Decimal
    custo_total: Decimal
    lucro_bruto: Decimal
    observacoes: str | None
    criado_em: datetime
    itens: list[ItemVendaRead]


class VendaUpdate(BaseModel):
    cliente_id: int = Field(gt=0)
    data_venda: date
    vencimento: date | None = None
    desconto_total: Decimal = Field(default=Decimal("0.00"), ge=0, max_digits=12, decimal_places=2)
    tipo_desconto: Literal["valor", "percentual"] = "valor"
    observacoes: str | None = Field(default=None, max_length=2000)
    itens: list[ItemVendaCreate] = Field(min_length=1)


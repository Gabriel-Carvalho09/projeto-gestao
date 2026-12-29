from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator

FORMAS_PAGAMENTO = ("pix", "dinheiro", "cartao_credito", "cartao_debito", "outro")
CATEGORIAS_DESPESA = ("frete", "transporte", "embalagens", "divulgacao", "outros")


class PagamentoCreate(BaseModel):
    valor_recebido: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    data_pagamento: date
    forma_pagamento: str
    observacoes: str | None = Field(default=None, max_length=2000)
    chave_idempotencia: str | None = Field(default=None, max_length=100)

    @field_validator("forma_pagamento")
    @classmethod
    def validar_forma(cls, value: str) -> str:
        if value not in FORMAS_PAGAMENTO:
            raise ValueError("Forma de pagamento inválida.")
        return value


class PagamentoRead(PagamentoCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    venda_id: int
    criado_em: datetime


class DespesaCreate(BaseModel):
    descricao: str = Field(min_length=1, max_length=200)
    categoria: str | None = None
    valor: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    data_despesa: date
    observacoes: str | None = Field(default=None, max_length=2000)

    @field_validator("descricao")
    @classmethod
    def limpar_descricao(cls, value: str) -> str:
        value = " ".join(value.split())
        if not value:
            raise ValueError("Informe a descrição da despesa.")
        return value

    @field_validator("categoria")
    @classmethod
    def validar_categoria(cls, value: str | None) -> str | None:
        if value is not None and value not in CATEGORIAS_DESPESA:
            raise ValueError("Categoria de despesa inválida.")
        return value


class DespesaUpdate(BaseModel):
    descricao: str | None = Field(default=None, min_length=1, max_length=200)
    categoria: str | None = None
    valor: Decimal | None = Field(default=None, gt=0, max_digits=12, decimal_places=2)
    data_despesa: date | None = None
    observacoes: str | None = Field(default=None, max_length=2000)

    @field_validator("categoria")
    @classmethod
    def validar_categoria(cls, value: str | None) -> str | None:
        if value is not None and value not in CATEGORIAS_DESPESA:
            raise ValueError("Categoria de despesa inválida.")
        return value


class DespesaRead(DespesaCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    criado_em: datetime


class ContaReceberRead(BaseModel):
    venda_id: int
    cliente_id: int
    cliente_nome: str
    data_venda: date
    valor_total: Decimal
    valor_recebido: Decimal
    saldo_pendente: Decimal
    vencimento: date | None
    situacao: str


class ResumoFinanceiro(BaseModel):
    data_inicio: date | None
    data_fim: date | None
    total_vendido: Decimal
    total_recebido: Decimal
    total_pendente: Decimal
    total_vencido: Decimal
    custo_produtos_vendidos: Decimal
    lucro_bruto_vendas: Decimal
    despesas_operacionais: Decimal
    resultado_apos_despesas: Decimal

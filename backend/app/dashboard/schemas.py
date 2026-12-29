from datetime import date
from decimal import Decimal

from pydantic import BaseModel


class DashboardSerie(BaseModel):
    periodo: str
    total_vendido: Decimal
    lucro_bruto: Decimal


class DashboardMarca(BaseModel):
    marca: str
    total_vendido: Decimal
    quantidade: int


class DashboardProduto(BaseModel):
    nome_produto: str
    marca: str
    quantidade: int
    total_vendido: Decimal


class DashboardVendaRecente(BaseModel):
    id: int
    cliente_id: int
    cliente_nome: str
    data_venda: date
    valor_total: Decimal
    situacao_pagamento: str


class DashboardAniversariante(BaseModel):
    id: int
    nome: str
    telefone: str
    dia: int


class DashboardComparacao(BaseModel):
    total_vendido: Decimal
    lucro_bruto: Decimal
    despesas_operacionais: Decimal
    total_recebido: Decimal


class DashboardResumo(BaseModel):
    data_inicio: date
    data_fim: date
    periodo_anterior_inicio: date
    periodo_anterior_fim: date
    total_vendido: Decimal
    quantidade_vendas: int
    ticket_medio: Decimal
    custo_produtos_vendidos: Decimal
    lucro_bruto: Decimal
    despesas_operacionais: Decimal
    resultado_apos_despesas: Decimal
    total_recebido: Decimal
    saldo_a_receber: Decimal
    quantidade_clientes: int
    comparacao_anterior: DashboardComparacao
    evolucao_vendas: list[DashboardSerie]
    vendas_por_marca: list[DashboardMarca]
    produtos_mais_vendidos: list[DashboardProduto]
    vendas_recentes: list[DashboardVendaRecente]
    aniversariantes: list[DashboardAniversariante]

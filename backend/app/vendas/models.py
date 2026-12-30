from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import Date, DateTime, ForeignKey, Integer, Numeric, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base


class Venda(Base):
    __tablename__ = "vendas"

    id: Mapped[int] = mapped_column(primary_key=True)
    consultora_id: Mapped[int | None] = mapped_column(ForeignKey("usuarios.id", ondelete="RESTRICT"), nullable=True, index=True)
    cliente_id: Mapped[int] = mapped_column(ForeignKey("clientes.id", ondelete="RESTRICT"), nullable=False, index=True)
    data_venda: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    vencimento: Mapped[date | None] = mapped_column(Date, nullable=True, index=True)
    desconto_total: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=Decimal("0.00"))
    tipo_desconto: Mapped[str] = mapped_column(String(12), nullable=False, default="valor", server_default="valor")
    valor_total: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    custo_total: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    lucro_bruto: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    observacoes: Mapped[str | None] = mapped_column(Text, nullable=True)
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    itens: Mapped[list["ItemVenda"]] = relationship(back_populates="venda", cascade="all, delete-orphan", order_by="ItemVenda.id")
    pagamentos: Mapped[list["Pagamento"]] = relationship(back_populates="venda", cascade="all, delete-orphan", order_by="Pagamento.data_pagamento")


class ItemVenda(Base):
    __tablename__ = "venda_itens"

    id: Mapped[int] = mapped_column(primary_key=True)
    venda_id: Mapped[int] = mapped_column(ForeignKey("vendas.id", ondelete="CASCADE"), nullable=False, index=True)
    nome_produto: Mapped[str] = mapped_column(String(160), nullable=False)
    marca: Mapped[str] = mapped_column(String(100), nullable=False)
    quantidade: Mapped[int] = mapped_column(Integer, nullable=False)
    custo_unitario: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    preco_unitario: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)

    venda: Mapped[Venda] = relationship(back_populates="itens")


class Pagamento(Base):
    __tablename__ = "pagamentos"

    id: Mapped[int] = mapped_column(primary_key=True)
    venda_id: Mapped[int] = mapped_column(ForeignKey("vendas.id", ondelete="CASCADE"), nullable=False, index=True)
    valor_recebido: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    data_pagamento: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    forma_pagamento: Mapped[str] = mapped_column(String(30), nullable=False)
    observacoes: Mapped[str | None] = mapped_column(Text, nullable=True)
    # A chave só é idempotente dentro da própria venda; não é um identificador global.
    chave_idempotencia: Mapped[str | None] = mapped_column(String(100), nullable=True)
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    venda: Mapped[Venda] = relationship(back_populates="pagamentos")

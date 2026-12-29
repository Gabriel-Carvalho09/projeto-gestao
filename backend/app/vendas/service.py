from datetime import date
from decimal import Decimal, ROUND_HALF_UP

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.clientes.models import Cliente
from app.vendas.models import ItemVenda, Venda
from app.vendas.schemas import VendaCreate

CENTAVOS = Decimal("0.01")


def moeda(valor: Decimal) -> Decimal:
    return valor.quantize(CENTAVOS, rounding=ROUND_HALF_UP)


def criar_venda(db: Session, dados: VendaCreate) -> Venda:
    cliente = db.get(Cliente, dados.cliente_id)
    if cliente is None:
        raise LookupError("Cliente não encontrado.")

    subtotal = moeda(sum((item.quantidade * item.preco_unitario for item in dados.itens), Decimal("0")))
    desconto = moeda(dados.desconto_total)
    if desconto > subtotal:
        raise ValueError("O desconto não pode ser superior ao subtotal da venda.")
    custo_total = moeda(sum((item.quantidade * item.custo_unitario for item in dados.itens), Decimal("0")))
    valor_total = moeda(subtotal - desconto)
    venda = Venda(
        cliente_id=dados.cliente_id,
        data_venda=dados.data_venda,
        vencimento=dados.vencimento,
        desconto_total=desconto,
        valor_total=valor_total,
        custo_total=custo_total,
        lucro_bruto=moeda(valor_total - custo_total),
        observacoes=dados.observacoes,
        itens=[ItemVenda(**item.model_dump()) for item in dados.itens],
    )
    db.add(venda)
    db.commit()
    db.refresh(venda)
    return venda


def listar_vendas(db: Session, cliente_id: int | None = None, data_inicio: date | None = None, data_fim: date | None = None) -> list[Venda]:
    query = select(Venda).options(selectinload(Venda.itens)).order_by(Venda.data_venda.desc(), Venda.id.desc())
    if cliente_id is not None:
        query = query.where(Venda.cliente_id == cliente_id)
    if data_inicio is not None:
        query = query.where(Venda.data_venda >= data_inicio)
    if data_fim is not None:
        query = query.where(Venda.data_venda <= data_fim)
    return list(db.scalars(query).all())


def obter_venda(db: Session, venda_id: int) -> Venda | None:
    return db.scalar(select(Venda).options(selectinload(Venda.itens)).where(Venda.id == venda_id))

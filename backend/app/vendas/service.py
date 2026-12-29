from datetime import date
from decimal import Decimal, ROUND_HALF_UP

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.clientes.models import Cliente
from app.vendas.models import ItemVenda, Pagamento, Venda
from app.vendas.schemas import VendaCreate, VendaUpdate

CENTAVOS = Decimal("0.01")


def moeda(valor: Decimal) -> Decimal:
    return valor.quantize(CENTAVOS, rounding=ROUND_HALF_UP)


def calcular_desconto(valor: Decimal, tipo: str, subtotal: Decimal) -> Decimal:
    if tipo == "percentual":
        if valor < 0 or valor > Decimal("100"):
            raise ValueError("O desconto percentual deve estar entre 0 e 100%.")
        return moeda(subtotal * valor / Decimal("100"))
    if tipo != "valor":
        raise ValueError("Tipo de desconto inválido.")
    desconto = moeda(valor)
    if desconto > subtotal:
        raise ValueError("O desconto não pode ser superior ao subtotal da venda.")
    return desconto


def criar_venda(db: Session, dados: VendaCreate, consultora_id: int) -> Venda:
    cliente = db.scalar(select(Cliente).where(Cliente.id == dados.cliente_id, Cliente.consultora_id == consultora_id))
    if cliente is None:
        raise LookupError("Cliente não encontrado.")

    subtotal = moeda(sum((item.quantidade * item.preco_unitario for item in dados.itens), Decimal("0")))
    desconto = calcular_desconto(dados.desconto_total, dados.tipo_desconto, subtotal)
    if desconto > subtotal:
        raise ValueError("O desconto não pode ser superior ao subtotal da venda.")
    custo_total = moeda(sum((item.quantidade * item.custo_unitario for item in dados.itens), Decimal("0")))
    valor_total = moeda(subtotal - desconto)
    venda = Venda(
        consultora_id=consultora_id,
        cliente_id=dados.cliente_id,
        data_venda=dados.data_venda,
        vencimento=dados.vencimento,
        desconto_total=desconto,
        tipo_desconto=dados.tipo_desconto,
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


def listar_vendas(db: Session, cliente_id: int | None = None, data_inicio: date | None = None, data_fim: date | None = None, consultora_id: int | None = None) -> list[Venda]:
    query = select(Venda).options(selectinload(Venda.itens)).where(Venda.consultora_id == consultora_id).order_by(Venda.data_venda.desc(), Venda.id.desc())
    if cliente_id is not None:
        query = query.where(Venda.cliente_id == cliente_id)
    if data_inicio is not None:
        query = query.where(Venda.data_venda >= data_inicio)
    if data_fim is not None:
        query = query.where(Venda.data_venda <= data_fim)
    return list(db.scalars(query).all())


def obter_venda(db: Session, venda_id: int, consultora_id: int | None = None) -> Venda | None:
    return db.scalar(select(Venda).options(selectinload(Venda.itens)).where(Venda.id == venda_id, Venda.consultora_id == consultora_id))


def atualizar_venda(db: Session, venda: Venda, dados: VendaUpdate, consultora_id: int | None = None) -> Venda:
    if db.scalar(select(Cliente).where(Cliente.id == dados.cliente_id, Cliente.consultora_id == consultora_id)) is None:
        raise LookupError("Cliente não encontrado.")
    subtotal = moeda(sum((item.quantidade * item.preco_unitario for item in dados.itens), Decimal("0")))
    desconto = calcular_desconto(dados.desconto_total, dados.tipo_desconto, subtotal)
    if desconto > subtotal:
        raise ValueError("O desconto não pode ser superior ao subtotal da venda.")
    custo_total = moeda(sum((item.quantidade * item.custo_unitario for item in dados.itens), Decimal("0")))
    valor_total = moeda(subtotal - desconto)
    recebido = moeda(db.scalar(select(func.coalesce(func.sum(Pagamento.valor_recebido), 0)).where(Pagamento.venda_id == venda.id)))
    if valor_total < recebido:
        raise ValueError(f"O total da venda não pode ser inferior ao valor já recebido de R$ {recebido}.")
    venda.cliente_id = dados.cliente_id
    venda.data_venda = dados.data_venda
    venda.vencimento = dados.vencimento
    venda.desconto_total = desconto
    venda.tipo_desconto = dados.tipo_desconto
    venda.valor_total = valor_total
    venda.custo_total = custo_total
    venda.lucro_bruto = moeda(valor_total - custo_total)
    venda.observacoes = dados.observacoes
    venda.itens.clear()
    venda.itens.extend(ItemVenda(**item.model_dump()) for item in dados.itens)
    db.commit()
    db.refresh(venda)
    return venda


def excluir_venda(db: Session, venda: Venda) -> None:
    pagamentos = db.scalar(select(func.count(Pagamento.id)).where(Pagamento.venda_id == venda.id)) or 0
    if pagamentos > 0:
        raise ValueError("Esta venda possui pagamentos registrados. É necessário estornar os pagamentos antes de excluir a venda.")
    db.delete(venda)
    db.commit()

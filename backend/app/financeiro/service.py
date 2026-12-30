from datetime import date
from decimal import Decimal, ROUND_HALF_UP

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.clientes.models import Cliente
from app.financeiro.models import Despesa
from app.financeiro.schemas import DespesaCreate, DespesaUpdate, PagamentoCreate
from app.vendas.models import Pagamento, Venda

CENTAVOS = Decimal("0.01")


def moeda(valor: Decimal) -> Decimal:
    return (valor or Decimal("0")).quantize(CENTAVOS, rounding=ROUND_HALF_UP)


def total_pago(db: Session, venda_id: int) -> Decimal:
    return moeda(db.scalar(select(func.coalesce(func.sum(Pagamento.valor_recebido), 0)).where(Pagamento.venda_id == venda_id)))


def situacao(venda: Venda, recebido: Decimal, hoje: date | None = None) -> str:
    saldo = moeda(venda.valor_total - recebido)
    if saldo <= 0:
        return "paga"
    if venda.vencimento and venda.vencimento < (hoje or date.today()):
        return "atrasada"
    if recebido > 0:
        return "parcialmente_paga"
    return "pendente"


def registrar_pagamento(db: Session, venda_id: int, dados: PagamentoCreate, consultora_id: int | None = None) -> Pagamento:
    venda = db.scalar(select(Venda).where(Venda.id == venda_id, Venda.consultora_id == consultora_id).with_for_update())
    if venda is None:
        raise LookupError("Venda não encontrada.")
    if dados.chave_idempotencia:
        existente = db.scalar(select(Pagamento).where(
            Pagamento.venda_id == venda_id,
            Pagamento.chave_idempotencia == dados.chave_idempotencia,
        ))
        if existente:
            return existente
    recebido = total_pago(db, venda_id)
    saldo = moeda(venda.valor_total - recebido)
    if dados.valor_recebido > saldo:
        raise ValueError(f"O pagamento não pode superar o saldo pendente de R$ {saldo}.")
    pagamento = Pagamento(venda_id=venda_id, **dados.model_dump())
    db.add(pagamento)
    db.commit()
    db.refresh(pagamento)
    return pagamento


def listar_pagamentos(db: Session, venda_id: int, consultora_id: int | None = None) -> list[Pagamento]:
    return list(db.scalars(select(Pagamento).join(Venda, Pagamento.venda_id == Venda.id).where(Pagamento.venda_id == venda_id, Venda.consultora_id == consultora_id).order_by(Pagamento.data_pagamento, Pagamento.id)).all())


def listar_contas(db: Session, inicio: date | None, fim: date | None, consultora_id: int | None = None) -> list[dict]:
    query = select(Venda, Cliente).join(Cliente, Cliente.id == Venda.cliente_id).where(Venda.consultora_id == consultora_id).order_by(Venda.data_venda.desc(), Venda.id.desc())
    if inicio: query = query.where(Venda.data_venda >= inicio)
    if fim: query = query.where(Venda.data_venda <= fim)
    return [{"venda_id": v.id, "cliente_id": v.cliente_id, "cliente_nome": c.nome, "data_venda": v.data_venda,
             "valor_total": v.valor_total, "valor_recebido": total_pago(db, v.id),
             "saldo_pendente": moeda(v.valor_total - total_pago(db, v.id)), "vencimento": v.vencimento,
             "situacao": situacao(v, total_pago(db, v.id))} for v, c in db.execute(query)]


def criar_despesa(db: Session, dados: DespesaCreate, consultora_id: int | None = None) -> Despesa:
    despesa = Despesa(**dados.model_dump(), consultora_id=consultora_id); db.add(despesa); db.commit(); db.refresh(despesa); return despesa


def listar_despesas(db: Session, inicio: date | None, fim: date | None, categoria: str | None, consultora_id: int | None = None) -> list[Despesa]:
    query = select(Despesa).where(Despesa.consultora_id == consultora_id).order_by(Despesa.data_despesa.desc(), Despesa.id.desc())
    if inicio: query = query.where(Despesa.data_despesa >= inicio)
    if fim: query = query.where(Despesa.data_despesa <= fim)
    if categoria: query = query.where(Despesa.categoria == categoria)
    return list(db.scalars(query).all())


def editar_despesa(db: Session, despesa: Despesa, dados: DespesaUpdate) -> Despesa:
    for campo, valor in dados.model_dump(exclude_unset=True).items(): setattr(despesa, campo, valor)
    db.commit(); db.refresh(despesa); return despesa


def resumo(db: Session, inicio: date | None, fim: date | None, consultora_id: int | None = None) -> dict:
    contas = listar_contas(db, inicio, fim, consultora_id)
    vendas_query = select(Venda).where(Venda.consultora_id == consultora_id)
    if inicio: vendas_query = vendas_query.where(Venda.data_venda >= inicio)
    if fim: vendas_query = vendas_query.where(Venda.data_venda <= fim)
    vendas = list(db.scalars(vendas_query).all())
    despesas = listar_despesas(db, inicio, fim, None, consultora_id)
    total_vendido = moeda(sum((v.valor_total for v in vendas), Decimal("0")))
    recebido = moeda(sum((item["valor_recebido"] for item in contas), Decimal("0")))
    pendente = moeda(sum((item["saldo_pendente"] for item in contas), Decimal("0")))
    vencido = moeda(sum((item["saldo_pendente"] for item in contas if item["situacao"] == "atrasada"), Decimal("0")))
    custos = moeda(sum((v.custo_total for v in vendas), Decimal("0")))
    lucro = moeda(sum((v.lucro_bruto for v in vendas), Decimal("0")))
    total_despesas = moeda(sum((d.valor for d in despesas), Decimal("0")))
    return {"data_inicio": inicio, "data_fim": fim, "total_vendido": total_vendido, "total_recebido": recebido,
            "total_pendente": pendente, "total_vencido": vencido, "custo_produtos_vendidos": custos,
            "lucro_bruto_vendas": lucro, "despesas_operacionais": total_despesas,
            "resultado_apos_despesas": moeda(lucro - total_despesas)}

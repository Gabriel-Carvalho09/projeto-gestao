from calendar import monthrange
from datetime import date, timedelta
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.clientes.models import Cliente
from app.dashboard.schemas import DashboardResumo
from app.financeiro.models import Despesa
from app.financeiro.service import moeda, situacao
from app.vendas.models import Pagamento, Venda


def periodo_atual() -> tuple[date, date]:
    hoje = date.today()
    return hoje.replace(day=1), hoje.replace(day=monthrange(hoje.year, hoje.month)[1])


def resolver_periodo(inicio: date | None, fim: date | None) -> tuple[date, date]:
    if inicio is None and fim is None:
        return periodo_atual()
    inicio = inicio or fim
    fim = fim or inicio
    if inicio > fim:
        raise ValueError("A data inicial não pode ser posterior à data final.")
    return inicio, fim


def periodo_anterior(inicio: date, fim: date) -> tuple[date, date]:
    primeiro = inicio.day == 1 and fim.day == monthrange(fim.year, fim.month)[1]
    if primeiro:
        mes = inicio.month - 1 or 12
        ano = inicio.year - (1 if inicio.month == 1 else 0)
        return date(ano, mes, 1), date(ano, mes, monthrange(ano, mes)[1])
    dias = (fim - inicio).days + 1
    anterior_fim = inicio - timedelta(days=1)
    return anterior_fim - timedelta(days=dias - 1), anterior_fim


def _vendas(db: Session, inicio: date, fim: date, consultora_id: int) -> list[Venda]:
    query = (
        select(Venda)
        .options(selectinload(Venda.itens))
        .where(Venda.data_venda >= inicio, Venda.data_venda <= fim, Venda.consultora_id == consultora_id)
        .order_by(Venda.data_venda.desc(), Venda.id.desc())
    )
    return list(db.scalars(query).all())


def _pagamentos_por_venda(db: Session, venda_ids: list[int], inicio: date, fim: date) -> tuple[dict[int, Decimal], dict[int, Decimal]]:
    if not venda_ids:
        return {}, {}
    todos = db.execute(
        select(Pagamento.venda_id, func.coalesce(func.sum(Pagamento.valor_recebido), 0))
        .where(Pagamento.venda_id.in_(venda_ids))
        .group_by(Pagamento.venda_id)
    )
    no_periodo = db.execute(
        select(Pagamento.venda_id, func.coalesce(func.sum(Pagamento.valor_recebido), 0))
        .where(Pagamento.venda_id.in_(venda_ids), Pagamento.data_pagamento >= inicio, Pagamento.data_pagamento <= fim)
        .group_by(Pagamento.venda_id)
    )
    return ({venda_id: moeda(total) for venda_id, total in todos}, {venda_id: moeda(total) for venda_id, total in no_periodo})


def _calcular(db: Session, inicio: date, fim: date, consultora_id: int, incluir_detalhes: bool = True) -> dict:
    vendas = _vendas(db, inicio, fim, consultora_id)
    ids = [v.id for v in vendas]
    pagos, recebidos_periodo = _pagamentos_por_venda(db, ids, inicio, fim)
    total_vendido = moeda(sum((v.valor_total for v in vendas), Decimal("0")))
    custo = moeda(sum((v.custo_total for v in vendas), Decimal("0")))
    lucro = moeda(sum((v.lucro_bruto for v in vendas), Decimal("0")))
    recebido = moeda(sum(recebidos_periodo.values(), Decimal("0")))
    saldo = moeda(sum((moeda(v.valor_total - pagos.get(v.id, Decimal("0"))) for v in vendas), Decimal("0")))
    despesas = db.scalars(select(Despesa).where(Despesa.data_despesa >= inicio, Despesa.data_despesa <= fim, Despesa.consultora_id == consultora_id)).all()
    total_despesas = moeda(sum((d.valor for d in despesas), Decimal("0")))
    base = {
        "total_vendido": total_vendido, "quantidade_vendas": len(vendas),
        "ticket_medio": moeda(total_vendido / len(vendas)) if vendas else Decimal("0.00"),
        "custo_produtos_vendidos": custo, "lucro_bruto": lucro,
        "despesas_operacionais": total_despesas, "resultado_apos_despesas": moeda(lucro - total_despesas),
        "total_recebido": recebido, "saldo_a_receber": saldo,
    }
    if not incluir_detalhes:
        return base

    clientes = {c.id: c for c in db.scalars(select(Cliente).where(Cliente.id.in_([v.cliente_id for v in vendas]), Cliente.consultora_id == consultora_id)).all()}
    por_dia: dict[str, tuple[Decimal, Decimal]] = {}
    por_marca: dict[str, tuple[Decimal, int]] = {}
    produtos: dict[tuple[str, str], tuple[int, Decimal]] = {}
    for venda in vendas:
        chave = venda.data_venda.isoformat()
        vendido, lucro_dia = por_dia.get(chave, (Decimal("0"), Decimal("0")))
        por_dia[chave] = (vendido + venda.valor_total, lucro_dia + venda.lucro_bruto)
        subtotal = sum((item.quantidade * item.preco_unitario for item in venda.itens), Decimal("0"))
        for item in venda.itens:
            bruto = Decimal(item.quantidade) * item.preco_unitario
            receita = bruto - (venda.desconto_total * bruto / subtotal if subtotal else Decimal("0"))
            marca_total, marca_qtd = por_marca.get(item.marca, (Decimal("0"), 0))
            por_marca[item.marca] = (marca_total + receita, marca_qtd + item.quantidade)
            produto_qtd, produto_total = produtos.get((item.nome_produto, item.marca), (0, Decimal("0")))
            produtos[(item.nome_produto, item.marca)] = (produto_qtd + item.quantidade, produto_total + receita)
    step_month = (fim - inicio).days > 62
    series: dict[str, tuple[Decimal, Decimal]] = {}
    for chave, values in por_dia.items():
        label = chave[:7] if step_month else chave
        old = series.get(label, (Decimal("0"), Decimal("0")))
        series[label] = (old[0] + values[0], old[1] + values[1])
    base.update({
        "evolucao_vendas": [{"periodo": k, "total_vendido": moeda(v[0]), "lucro_bruto": moeda(v[1])} for k, v in sorted(series.items())],
        "vendas_por_marca": [{"marca": k, "total_vendido": moeda(v[0]), "quantidade": v[1]} for k, v in sorted(por_marca.items(), key=lambda x: x[1][0], reverse=True)],
        "produtos_mais_vendidos": [{"nome_produto": k[0], "marca": k[1], "quantidade": v[0], "total_vendido": moeda(v[1])} for k, v in sorted(produtos.items(), key=lambda x: x[1][0], reverse=True)[:5]],
        "vendas_recentes": [{"id": v.id, "cliente_id": v.cliente_id, "cliente_nome": clientes.get(v.cliente_id).nome if clientes.get(v.cliente_id) else "Cliente", "data_venda": v.data_venda, "valor_total": v.valor_total, "situacao_pagamento": situacao(v, pagos.get(v.id, Decimal("0")))} for v in vendas[:10]],
    })
    mes = inicio.month
    base["aniversariantes"] = [{"id": c.id, "nome": c.nome, "telefone": c.telefone, "dia": c.data_nascimento.day} for c in db.scalars(select(Cliente).where(Cliente.data_nascimento.is_not(None), Cliente.consultora_id == consultora_id)).all() if c.data_nascimento and c.data_nascimento.month == mes]
    base["aniversariantes"].sort(key=lambda item: item["dia"])
    return base


def dashboard_resumo(db: Session, inicio: date | None, fim: date | None, consultora_id: int) -> DashboardResumo:
    inicio, fim = resolver_periodo(inicio, fim)
    anterior_inicio, anterior_fim = periodo_anterior(inicio, fim)
    atual = _calcular(db, inicio, fim, consultora_id)
    anterior = _calcular(db, anterior_inicio, anterior_fim, consultora_id, incluir_detalhes=False)
    clientes = db.scalar(select(func.count(Cliente.id)).where(Cliente.consultora_id == consultora_id)) or 0
    atual.update({"data_inicio": inicio, "data_fim": fim, "periodo_anterior_inicio": anterior_inicio, "periodo_anterior_fim": anterior_fim, "quantidade_clientes": clientes,
                  "comparacao_anterior": {k: anterior[k] for k in ("total_vendido", "lucro_bruto", "despesas_operacionais", "total_recebido")}})
    return DashboardResumo.model_validate(atual)

import re

from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.clientes.models import Cliente
from app.vendas.models import Venda


def normalizar_telefone(valor: str) -> str:
    digits = re.sub(r"\D", "", valor)
    if digits.startswith("55"):
        digits = digits[2:]
    if len(digits) not in (10, 11):
        raise ValueError("Informe um telefone brasileiro com DDD (10 ou 11 dígitos).")
    if digits[:2] in {"00", "01", "02", "03", "04", "05", "06", "07", "08", "09"}:
        raise ValueError("Informe um DDD brasileiro válido.")
    if len(digits) == 11 and digits[2] != "9":
        raise ValueError("Celular deve ter 9 dígitos após o DDD.")
    if len(digits) == 10 and digits[2] not in "2345":
        raise ValueError("Telefone fixo deve ter um número válido após o DDD.")
    return f"+55{digits}"


def criar_cliente(db: Session, dados: dict, consultora_id: int) -> Cliente:
    dados["consultora_id"] = consultora_id
    cliente = Cliente(**dados)
    db.add(cliente)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        if "telefone" in str(exc).lower() or "uq_clientes_telefone" in str(exc).lower():
            raise ValueError("Já existe um cliente cadastrado com este telefone.") from exc
        raise
    db.refresh(cliente)
    return cliente


def listar_clientes(db: Session, busca: str | None = None, consultora_id: int | None = None) -> list[Cliente]:
    query = select(Cliente).where(Cliente.consultora_id == consultora_id).order_by(Cliente.nome)
    if busca and busca.strip():
        termo = busca.strip()
        digits = re.sub(r"\D", "", termo)
        filtros = [Cliente.nome.ilike(f"%{termo}%")]
        if digits:
            filtros.append(Cliente.telefone.like(f"%{digits}%"))
        query = query.where(or_(*filtros))
    return list(db.scalars(query).all())


def obter_cliente(db: Session, cliente_id: int, consultora_id: int | None = None) -> Cliente | None:
    return db.scalar(select(Cliente).where(Cliente.id == cliente_id, Cliente.consultora_id == consultora_id))


def atualizar_cliente(db: Session, cliente: Cliente, dados: dict) -> Cliente:
    for campo, valor in dados.items():
        setattr(cliente, campo, valor)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        if "telefone" in str(exc).lower() or "uq_clientes_telefone" in str(exc).lower():
            raise ValueError("Já existe um cliente cadastrado com este telefone.") from exc
        raise
    db.refresh(cliente)
    return cliente


def excluir_cliente(db: Session, cliente: Cliente) -> None:
    if (db.scalar(select(func.count(Venda.id)).where(Venda.cliente_id == cliente.id)) or 0) > 0:
        raise ValueError("Este cliente possui vendas registradas e não pode ser excluído.")
    db.delete(cliente)
    db.commit()

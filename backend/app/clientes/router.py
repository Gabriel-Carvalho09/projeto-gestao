from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.clientes.schemas import ClienteCreate, ClienteRead, ClienteUpdate
from app.clientes.service import atualizar_cliente, criar_cliente, excluir_cliente, listar_clientes, obter_cliente
from app.db import get_db

router = APIRouter(prefix="/clientes", tags=["clientes"])


@router.post("", response_model=ClienteRead, status_code=status.HTTP_201_CREATED)
def criar(dados: ClienteCreate, db: Session = Depends(get_db)) -> ClienteRead:
    try:
        return criar_cliente(db, dados.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc


@router.get("", response_model=list[ClienteRead])
def listar(busca: str | None = Query(default=None, description="Busca por nome ou telefone"), db: Session = Depends(get_db)) -> list[ClienteRead]:
    return listar_clientes(db, busca)


@router.get("/{cliente_id}", response_model=ClienteRead)
def consultar(cliente_id: int, db: Session = Depends(get_db)) -> ClienteRead:
    cliente = obter_cliente(db, cliente_id)
    if cliente is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cliente não encontrado.")
    return cliente


@router.patch("/{cliente_id}", response_model=ClienteRead)
def editar(cliente_id: int, dados: ClienteUpdate, db: Session = Depends(get_db)) -> ClienteRead:
    cliente = obter_cliente(db, cliente_id)
    if cliente is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cliente não encontrado.")
    try:
        return atualizar_cliente(db, cliente, dados.model_dump(exclude_unset=True))
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc


@router.delete("/{cliente_id}", status_code=status.HTTP_204_NO_CONTENT)
def excluir(cliente_id: int, db: Session = Depends(get_db)) -> None:
    cliente = obter_cliente(db, cliente_id)
    if cliente is None:
        raise HTTPException(status_code=404, detail="Cliente não encontrado.")
    try:
        excluir_cliente(db, cliente)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc

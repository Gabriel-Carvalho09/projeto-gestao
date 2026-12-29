from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db import get_db
from app.vendas.schemas import VendaCreate, VendaRead
from app.vendas.service import criar_venda, listar_vendas, obter_venda

router = APIRouter(prefix="/vendas", tags=["vendas"])


def executar_criacao(dados: VendaCreate, db: Session) -> VendaRead:
    try:
        return criar_venda(db, dados)
    except LookupError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@router.post("", response_model=VendaRead, status_code=status.HTTP_201_CREATED)
def criar(dados: VendaCreate, db: Session = Depends(get_db)) -> VendaRead:
    return executar_criacao(dados, db)


@router.get("", response_model=list[VendaRead])
def listar(
    cliente_id: int | None = Query(default=None, gt=0),
    data_inicio: date | None = None,
    data_fim: date | None = None,
    db: Session = Depends(get_db),
) -> list[VendaRead]:
    if data_inicio and data_fim and data_inicio > data_fim:
        raise HTTPException(status_code=422, detail="A data inicial não pode ser posterior à data final.")
    return listar_vendas(db, cliente_id, data_inicio, data_fim)


@router.get("/{venda_id}", response_model=VendaRead)
def consultar(venda_id: int, db: Session = Depends(get_db)) -> VendaRead:
    venda = obter_venda(db, venda_id)
    if venda is None:
        raise HTTPException(status_code=404, detail="Venda não encontrada.")
    return venda

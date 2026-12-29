from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.db import get_db
from app.auth.models import Usuario
from app.auth.security import get_current_user, require_csrf
from app.vendas.schemas import VendaCreate, VendaRead, VendaUpdate
from app.vendas.service import atualizar_venda, criar_venda, excluir_venda, listar_vendas, obter_venda

router = APIRouter(prefix="/vendas", tags=["vendas"])


def executar_criacao(dados: VendaCreate, db: Session, user: Usuario) -> VendaRead:
    try:
        return criar_venda(db, dados, user.id)
    except LookupError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@router.post("", response_model=VendaRead, status_code=status.HTTP_201_CREATED)
def criar(dados: VendaCreate, db: Session = Depends(get_db), user: Usuario = Depends(require_csrf)) -> VendaRead:
    return executar_criacao(dados, db, user)


@router.get("", response_model=list[VendaRead])
def listar(
    cliente_id: int | None = Query(default=None, gt=0),
    data_inicio: date | None = None,
    data_fim: date | None = None,
    db: Session = Depends(get_db), user: Usuario = Depends(get_current_user),
) -> list[VendaRead]:
    if data_inicio and data_fim and data_inicio > data_fim:
        raise HTTPException(status_code=422, detail="A data inicial não pode ser posterior à data final.")
    return listar_vendas(db, cliente_id, data_inicio, data_fim, user.id)


@router.get("/{venda_id}", response_model=VendaRead)
def consultar(venda_id: int, db: Session = Depends(get_db), user: Usuario = Depends(get_current_user)) -> VendaRead:
    venda = obter_venda(db, venda_id, user.id)
    if venda is None:
        raise HTTPException(status_code=404, detail="Venda não encontrada.")
    return venda


@router.patch("/{venda_id}", response_model=VendaRead)
def editar(venda_id: int, dados: VendaUpdate, db: Session = Depends(get_db), user: Usuario = Depends(require_csrf)) -> VendaRead:
    venda = obter_venda(db, venda_id, user.id)
    if venda is None:
        raise HTTPException(status_code=404, detail="Venda não encontrada.")
    try:
        return atualizar_venda(db, venda, dados, user.id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.delete("/{venda_id}", status_code=status.HTTP_204_NO_CONTENT)
def excluir(venda_id: int, db: Session = Depends(get_db), user: Usuario = Depends(require_csrf)) -> Response:
    venda = obter_venda(db, venda_id, user.id)
    if venda is None:
        raise HTTPException(status_code=404, detail="Venda não encontrada.")
    try:
        excluir_venda(db, venda)
    except ValueError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return Response(status_code=204)

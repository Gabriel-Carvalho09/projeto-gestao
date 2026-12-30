from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.db import get_db
from app.auth.models import Usuario
from app.auth.security import get_current_user, require_csrf
from app.financeiro.schemas import ContaReceberRead, DespesaCreate, DespesaRead, DespesaUpdate, PagamentoCreate, PagamentoRead, ResumoFinanceiro
from app.financeiro.service import criar_despesa, editar_despesa, listar_contas, listar_despesas, listar_pagamentos, registrar_pagamento, resumo
from app.financeiro.models import Despesa

router = APIRouter(tags=["financeiro"])


def periodo(data_inicio: date | None, data_fim: date | None) -> None:
    if data_inicio and data_fim and data_inicio > data_fim:
        raise HTTPException(status_code=422, detail="A data inicial não pode ser posterior à data final.")


@router.post("/vendas/{venda_id}/pagamentos", response_model=PagamentoRead, status_code=status.HTTP_201_CREATED)
def registrar(venda_id: int, dados: PagamentoCreate, db: Session = Depends(get_db), user: Usuario = Depends(require_csrf)) -> PagamentoRead:
    try:
        return registrar_pagamento(db, venda_id, dados, user.id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/vendas/{venda_id}/pagamentos", response_model=list[PagamentoRead])
def consultar_pagamentos(venda_id: int, db: Session = Depends(get_db), user: Usuario = Depends(get_current_user)) -> list[PagamentoRead]:
    return listar_pagamentos(db, venda_id, user.id)


@router.get("/financeiro/contas-a-receber", response_model=list[ContaReceberRead])
def contas_a_receber(data_inicio: date | None = None, data_fim: date | None = None, db: Session = Depends(get_db), user: Usuario = Depends(get_current_user)) -> list[ContaReceberRead]:
    periodo(data_inicio, data_fim)
    return listar_contas(db, data_inicio, data_fim, user.id)


@router.get("/despesas", response_model=list[DespesaRead])
def listar(data_inicio: date | None = None, data_fim: date | None = None, categoria: str | None = Query(default=None), db: Session = Depends(get_db), user: Usuario = Depends(get_current_user)) -> list[DespesaRead]:
    periodo(data_inicio, data_fim)
    return listar_despesas(db, data_inicio, data_fim, categoria, user.id)


@router.post("/despesas", response_model=DespesaRead, status_code=status.HTTP_201_CREATED)
def criar(dados: DespesaCreate, db: Session = Depends(get_db), user: Usuario = Depends(require_csrf)) -> DespesaRead:
    return criar_despesa(db, dados, user.id)


@router.patch("/despesas/{despesa_id}", response_model=DespesaRead)
def editar(despesa_id: int, dados: DespesaUpdate, db: Session = Depends(get_db), user: Usuario = Depends(require_csrf)) -> DespesaRead:
    despesa = db.scalar(select(Despesa).where(Despesa.id == despesa_id, Despesa.consultora_id == user.id))
    if despesa is None: raise HTTPException(status_code=404, detail="Despesa não encontrada.")
    return editar_despesa(db, despesa, dados)


@router.delete("/despesas/{despesa_id}", status_code=status.HTTP_204_NO_CONTENT)
def excluir(despesa_id: int, db: Session = Depends(get_db), user: Usuario = Depends(require_csrf)) -> Response:
    despesa = db.scalar(select(Despesa).where(Despesa.id == despesa_id, Despesa.consultora_id == user.id))
    if despesa is None: raise HTTPException(status_code=404, detail="Despesa não encontrada.")
    db.delete(despesa); db.commit(); return Response(status_code=204)


@router.get("/financeiro/resumo", response_model=ResumoFinanceiro)
def consultar_resumo(data_inicio: date | None = None, data_fim: date | None = None, db: Session = Depends(get_db), user: Usuario = Depends(get_current_user)) -> ResumoFinanceiro:
    periodo(data_inicio, data_fim)
    return resumo(db, data_inicio, data_fim, user.id)

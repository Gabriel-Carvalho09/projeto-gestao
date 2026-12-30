from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app.auth.models import Usuario
from app.auth.security import get_current_user
from app.vendas.schemas import VendaRead
from app.vendas.service import listar_vendas

router = APIRouter(prefix="/clientes", tags=["vendas"])


@router.get("/{cliente_id}/vendas", response_model=list[VendaRead])
def listar_do_cliente(cliente_id: int, db: Session = Depends(get_db), user: Usuario = Depends(get_current_user)) -> list[VendaRead]:
    return listar_vendas(db, cliente_id=cliente_id, consultora_id=user.id)

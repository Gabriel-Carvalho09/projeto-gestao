from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.dashboard.schemas import DashboardResumo
from app.dashboard.service import dashboard_resumo
from app.db import get_db

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/resumo", response_model=DashboardResumo)
def resumo(data_inicio: date | None = None, data_fim: date | None = None, db: Session = Depends(get_db)) -> DashboardResumo:
    try:
        return dashboard_resumo(db, data_inicio, data_fim)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

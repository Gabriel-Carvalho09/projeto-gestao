from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.clientes.router import router as clientes_router
from app.vendas.router import router as vendas_router
from app.vendas.clientes_router import router as cliente_vendas_router
from app.financeiro.router import router as financeiro_router
from app.dashboard.router import router as dashboard_router
from app.auth.router import router as auth_router

app = FastAPI(title="Projeto Gestão API", version="0.1.0", description="API inicial para gestão comercial de consultoras de venda direta.")
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.include_router(clientes_router)
app.include_router(vendas_router)
app.include_router(cliente_vendas_router)
app.include_router(financeiro_router)
app.include_router(dashboard_router)
app.include_router(auth_router)


@app.get("/health", tags=["infraestrutura"])
def health() -> dict[str, str]:
    """Indica que a API está disponível."""
    return {"status": "ok"}


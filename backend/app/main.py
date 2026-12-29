from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings

app = FastAPI(title="Projeto Gestão API", version="0.1.0", description="API inicial para gestão comercial de consultoras de venda direta.")
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])


@app.get("/health", tags=["infraestrutura"])
def health() -> dict[str, str]:
    """Indica que a API está disponível."""
    return {"status": "ok"}


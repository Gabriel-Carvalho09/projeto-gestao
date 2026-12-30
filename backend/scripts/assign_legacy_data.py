"""Explicitly associate all unassigned legacy rows with one chosen user."""
import argparse
import sys

from sqlalchemy import select, update

from app.auth.models import Usuario
from app.clientes.models import Cliente
from app.vendas.models import Venda
from app.financeiro.models import Despesa
from app.db import SessionLocal


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--email", required=True)
    parser.add_argument("--confirm", action="store_true", help="confirma a associação dos registros sem proprietário")
    args = parser.parse_args()
    if not args.confirm:
        raise SystemExit("Use --confirm após conferir o e-mail da primeira consultora.")
    with SessionLocal() as db:
        user = db.scalar(select(Usuario).where(Usuario.email == args.email.strip().lower()))
        if user is None:
            raise SystemExit("Usuário não encontrado.")
        for model in (Cliente, Venda, Despesa):
            db.execute(update(model).where(model.consultora_id.is_(None)).values(consultora_id=user.id))
        db.commit()
    print("Registros legados sem proprietário foram associados somente ao usuário escolhido.")


if __name__ == "__main__":
    sys.path.insert(0, ".")
    main()

"""Create the first local consultora without putting a password in source control."""
import getpass
import sys

from sqlalchemy import select

from app.auth.models import Usuario
from app.auth.security import normalize_email, password_hasher
from app.db import SessionLocal


def main() -> None:
    nome = input("Nome: ").strip()
    email = normalize_email(input("E-mail: "))
    senha = getpass.getpass("Senha (não será exibida): ")
    confirmacao = getpass.getpass("Repita a senha: ")
    if not nome or senha != confirmacao or len(senha) < 10:
        raise SystemExit("Nome obrigatório, senhas iguais e mínimo de 10 caracteres.")
    with SessionLocal() as db:
        if db.scalar(select(Usuario).where(Usuario.email == email)):
            raise SystemExit("Já existe um usuário com este e-mail.")
        db.add(Usuario(nome=nome, email=email, senha_hash=password_hasher.hash(senha), ativo=True, email_verificado=True))
        db.commit()
    print(f"Conta criada para {email}. Associe dados legados explicitamente antes do login.")


if __name__ == "__main__":
    sys.path.insert(0, ".")
    main()

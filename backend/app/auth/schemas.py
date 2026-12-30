from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class LoginRequest(BaseModel):
    email: EmailStr
    senha: str = Field(min_length=1, max_length=256)


class RegisterRequest(BaseModel):
    nome: str = Field(min_length=2, max_length=160)
    email: EmailStr
    senha: str = Field(min_length=10, max_length=256)
    confirmar_senha: str = Field(min_length=1, max_length=256)

    @field_validator("nome")
    @classmethod
    def validar_nome(cls, value: str) -> str:
        value = " ".join(value.split())
        if len(value) < 2:
            raise ValueError("Informe seu nome completo.")
        return value


class UsuarioRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nome: str
    email: str
    ativo: bool
    email_verificado: bool
    criado_em: datetime
    atualizado_em: datetime


class MinhaContaRead(BaseModel):
    nome: str
    email: str
    google_vinculado: bool


class EmailRequest(BaseModel):
    email: EmailStr


class TokenRequest(BaseModel):
    token: str = Field(min_length=20)


class ResetPasswordRequest(BaseModel):
    token: str = Field(min_length=20)
    senha: str = Field(min_length=10, max_length=256)
    confirmar_senha: str = Field(min_length=1, max_length=256)

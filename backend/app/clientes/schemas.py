from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.clientes.service import normalizar_telefone


class ClienteBase(BaseModel):
    nome: str = Field(min_length=2, max_length=160)
    telefone: str = Field(min_length=10, max_length=20)
    observacoes: str | None = Field(default=None, max_length=2000)
    data_nascimento: date | None = None

    @field_validator("data_nascimento")
    @classmethod
    def validar_data_nascimento(cls, value: date | None) -> date | None:
        if value is not None and value > date.today():
            raise ValueError("A data de nascimento não pode ser futura.")
        return value

    @field_validator("nome")
    @classmethod
    def validar_nome(cls, value: str) -> str:
        value = " ".join(value.split())
        if len(value) < 2:
            raise ValueError("Informe o nome completo do cliente.")
        return value

    @field_validator("telefone")
    @classmethod
    def validar_telefone(cls, value: str) -> str:
        try:
            return normalizar_telefone(value)
        except ValueError as exc:
            raise ValueError(str(exc)) from exc


class ClienteCreate(ClienteBase):
    pass


class ClienteUpdate(BaseModel):
    nome: str | None = Field(default=None, min_length=2, max_length=160)
    telefone: str | None = Field(default=None, min_length=10, max_length=20)
    observacoes: str | None = Field(default=None, max_length=2000)
    data_nascimento: date | None = None

    @field_validator("data_nascimento")
    @classmethod
    def validar_data_nascimento(cls, value: date | None) -> date | None:
        if value is not None and value > date.today():
            raise ValueError("A data de nascimento não pode ser futura.")
        return value

    @field_validator("nome")
    @classmethod
    def validar_nome(cls, value: str | None) -> str | None:
        if value is None:
            return value
        value = " ".join(value.split())
        if len(value) < 2:
            raise ValueError("Informe o nome completo do cliente.")
        return value

    @field_validator("telefone")
    @classmethod
    def validar_telefone(cls, value: str | None) -> str | None:
        if value is None:
            return value
        return normalizar_telefone(value)


class ClienteRead(ClienteBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    criado_em: datetime
    atualizado_em: datetime

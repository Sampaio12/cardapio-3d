"""Schemas Pydantic v2: validação de entrada e serialização de saída."""

from __future__ import annotations

import re
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.models import TIPOS_3D

_SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def slugify(texto: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", texto.lower()).strip("-")
    return slug or "restaurante"


class RegisterIn(BaseModel):
    nome: str = Field(min_length=2, max_length=120)
    email: EmailStr
    senha: str = Field(min_length=8, max_length=128)
    descricao: str = Field(default="", max_length=2000)
    telefone: str = Field(default="", max_length=30)
    endereco: str = Field(default="", max_length=255)


class LoginIn(BaseModel):
    email: EmailStr
    senha: str = Field(min_length=1, max_length=128)


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


class RestaurantOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    slug: str
    email: EmailStr
    papel: str
    descricao: str
    telefone: str
    endereco: str


class RestaurantUpdateIn(BaseModel):
    nome: str | None = Field(default=None, min_length=2, max_length=120)
    descricao: str | None = Field(default=None, max_length=2000)
    telefone: str | None = Field(default=None, max_length=30)
    endereco: str | None = Field(default=None, max_length=255)


class CategoryIn(BaseModel):
    nome: str = Field(min_length=1, max_length=80)
    ordem: int = Field(default=0, ge=0, le=999)


class CategoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nome: str
    ordem: int


class ItemIn(BaseModel):
    categoria_id: int
    nome: str = Field(min_length=1, max_length=120)
    descricao: str = Field(default="", max_length=2000)
    preco: Decimal = Field(gt=0, le=Decimal("100000"))
    ingredientes: str = Field(default="", max_length=2000)
    tipo_3d: str = "executivo"
    ativo: bool = True

    @field_validator("tipo_3d")
    @classmethod
    def tipo_3d_valido(cls, v: str) -> str:
        if v not in TIPOS_3D:
            raise ValueError(f"tipo_3d deve ser um de: {', '.join(TIPOS_3D)}")
        return v


class ItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    categoria_id: int
    nome: str
    descricao: str
    preco: Decimal
    ingredientes: str
    tipo_3d: str
    ativo: bool


class PublicItemOut(ItemOut):
    categoria_nome: str


class PublicMenuOut(BaseModel):
    restaurante: str
    slug: str
    descricao: str
    telefone: str
    endereco: str
    categorias: list[CategoryOut]
    itens: list[PublicItemOut]


def validate_slug(slug: str) -> bool:
    return bool(_SLUG_RE.match(slug))

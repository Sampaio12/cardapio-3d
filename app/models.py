"""Modelos SQLAlchemy 2: restaurante (dono), categoria e item do cardápio."""

from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal

from sqlalchemy import Boolean, DateTime, ForeignKey, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

TIPOS_3D = ("burger", "pizza", "executivo", "sobremesa", "bebida")


def _utcnow() -> datetime:
    return datetime.now(UTC)


class Restaurant(Base):
    __tablename__ = "restaurants"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(120))
    slug: Mapped[str] = mapped_column(String(140), unique=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    senha_hash: Mapped[str] = mapped_column(String(255))
    papel: Mapped[str] = mapped_column(String(20), default="admin")
    descricao: Mapped[str] = mapped_column(Text, default="")
    telefone: Mapped[str] = mapped_column(String(30), default="")
    endereco: Mapped[str] = mapped_column(String(255), default="")
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)

    categorias: Mapped[list[Category]] = relationship(
        back_populates="restaurante", cascade="all, delete-orphan"
    )
    itens: Mapped[list[MenuItem]] = relationship(
        back_populates="restaurante", cascade="all, delete-orphan"
    )


class Category(Base):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(primary_key=True)
    restaurante_id: Mapped[int] = mapped_column(
        ForeignKey("restaurants.id", ondelete="CASCADE"), index=True
    )
    nome: Mapped[str] = mapped_column(String(80))
    ordem: Mapped[int] = mapped_column(default=0)

    restaurante: Mapped[Restaurant] = relationship(back_populates="categorias")
    itens: Mapped[list[MenuItem]] = relationship(
        back_populates="categoria", cascade="all, delete-orphan"
    )


class MenuItem(Base):
    __tablename__ = "menu_items"

    id: Mapped[int] = mapped_column(primary_key=True)
    restaurante_id: Mapped[int] = mapped_column(
        ForeignKey("restaurants.id", ondelete="CASCADE"), index=True
    )
    categoria_id: Mapped[int] = mapped_column(
        ForeignKey("categories.id", ondelete="CASCADE"), index=True
    )
    nome: Mapped[str] = mapped_column(String(120))
    descricao: Mapped[str] = mapped_column(Text, default="")
    preco: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    ingredientes: Mapped[str] = mapped_column(Text, default="")
    tipo_3d: Mapped[str] = mapped_column(String(20), default="executivo")
    ativo: Mapped[bool] = mapped_column(Boolean, default=True)
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)

    restaurante: Mapped[Restaurant] = relationship(back_populates="itens")
    categoria: Mapped[Category] = relationship(back_populates="itens")

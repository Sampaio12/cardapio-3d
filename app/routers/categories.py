"""CRUD de categorias — sempre isolado ao restaurante dono do token."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.cache import cache_invalida, menu_cache_key
from app.database import get_db
from app.deps import requer_admin
from app.models import Category, Restaurant
from app.schemas import CategoryIn, CategoryOut

router = APIRouter(prefix="/api/categorias", tags=["categorias"])


def _categoria_do_dono(db: Session, dono: Restaurant, categoria_id: int) -> Category:
    categoria = db.scalar(
        select(Category).where(
            Category.id == categoria_id, Category.restaurante_id == dono.id
        )
    )
    if categoria is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Categoria nao encontrada")
    return categoria


@router.get("", response_model=list[CategoryOut])
def listar(
    dono: Restaurant = Depends(requer_admin), db: Session = Depends(get_db)
) -> list[Category]:
    return list(
        db.scalars(
            select(Category)
            .where(Category.restaurante_id == dono.id)
            .order_by(Category.ordem, Category.id)
        )
    )


@router.post("", response_model=CategoryOut, status_code=status.HTTP_201_CREATED)
def criar(
    dados: CategoryIn,
    dono: Restaurant = Depends(requer_admin),
    db: Session = Depends(get_db),
) -> Category:
    categoria = Category(restaurante_id=dono.id, nome=dados.nome, ordem=dados.ordem)
    db.add(categoria)
    db.commit()
    db.refresh(categoria)
    cache_invalida(menu_cache_key(dono.slug))
    return categoria


@router.put("/{categoria_id}", response_model=CategoryOut)
def atualizar(
    categoria_id: int,
    dados: CategoryIn,
    dono: Restaurant = Depends(requer_admin),
    db: Session = Depends(get_db),
) -> Category:
    categoria = _categoria_do_dono(db, dono, categoria_id)
    categoria.nome = dados.nome
    categoria.ordem = dados.ordem
    db.commit()
    db.refresh(categoria)
    cache_invalida(menu_cache_key(dono.slug))
    return categoria


@router.delete("/{categoria_id}", status_code=status.HTTP_204_NO_CONTENT)
def remover(
    categoria_id: int,
    dono: Restaurant = Depends(requer_admin),
    db: Session = Depends(get_db),
) -> None:
    categoria = _categoria_do_dono(db, dono, categoria_id)
    db.delete(categoria)
    db.commit()
    cache_invalida(menu_cache_key(dono.slug))

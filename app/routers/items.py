"""CRUD de itens do cardápio — isolado ao restaurante dono do token."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.cache import cache_invalida, menu_cache_key
from app.database import get_db
from app.deps import requer_admin
from app.models import Category, MenuItem, Restaurant
from app.schemas import ItemIn, ItemOut

router = APIRouter(prefix="/api/itens", tags=["itens"])


def _item_do_dono(db: Session, dono: Restaurant, item_id: int) -> MenuItem:
    item = db.scalar(
        select(MenuItem).where(MenuItem.id == item_id, MenuItem.restaurante_id == dono.id)
    )
    if item is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Item nao encontrado")
    return item


def _valida_categoria(db: Session, dono: Restaurant, categoria_id: int) -> None:
    categoria = db.scalar(
        select(Category).where(
            Category.id == categoria_id, Category.restaurante_id == dono.id
        )
    )
    if categoria is None:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "Categoria invalida")


@router.get("", response_model=list[ItemOut])
def listar(
    dono: Restaurant = Depends(requer_admin),
    db: Session = Depends(get_db),
    busca: str = Query(default="", max_length=120),
) -> list[MenuItem]:
    stmt = select(MenuItem).where(MenuItem.restaurante_id == dono.id)
    if busca:
        stmt = stmt.where(MenuItem.nome.ilike(f"%{busca}%"))
    return list(db.scalars(stmt.order_by(MenuItem.id)))


@router.post("", response_model=ItemOut, status_code=status.HTTP_201_CREATED)
def criar(
    dados: ItemIn,
    dono: Restaurant = Depends(requer_admin),
    db: Session = Depends(get_db),
) -> MenuItem:
    _valida_categoria(db, dono, dados.categoria_id)
    item = MenuItem(restaurante_id=dono.id, **dados.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    cache_invalida(menu_cache_key(dono.slug))
    return item


@router.put("/{item_id}", response_model=ItemOut)
def atualizar(
    item_id: int,
    dados: ItemIn,
    dono: Restaurant = Depends(requer_admin),
    db: Session = Depends(get_db),
) -> MenuItem:
    item = _item_do_dono(db, dono, item_id)
    _valida_categoria(db, dono, dados.categoria_id)
    for campo, valor in dados.model_dump().items():
        setattr(item, campo, valor)
    db.commit()
    db.refresh(item)
    cache_invalida(menu_cache_key(dono.slug))
    return item


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def remover(
    item_id: int,
    dono: Restaurant = Depends(requer_admin),
    db: Session = Depends(get_db),
) -> None:
    item = _item_do_dono(db, dono, item_id)
    db.delete(item)
    db.commit()
    cache_invalida(menu_cache_key(dono.slug))

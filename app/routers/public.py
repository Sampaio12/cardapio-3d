"""Cardápio público por slug (sem autenticação), com cache."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.cache import cache_get_json, cache_set_json, menu_cache_key
from app.database import get_db
from app.models import Category, MenuItem, Restaurant
from app.schemas import PublicMenuOut

router = APIRouter(prefix="/api/publico", tags=["publico"])


def _monta_menu(db: Session, restaurante: Restaurant, busca: str) -> dict[str, object]:
    categorias = list(
        db.scalars(
            select(Category)
            .where(Category.restaurante_id == restaurante.id)
            .order_by(Category.ordem, Category.id)
        )
    )
    stmt = select(MenuItem).where(
        MenuItem.restaurante_id == restaurante.id, MenuItem.ativo.is_(True)
    )
    if busca:
        stmt = stmt.where(MenuItem.nome.ilike(f"%{busca}%"))
    itens = list(db.scalars(stmt.order_by(MenuItem.id)))
    nomes_categorias = {c.id: c.nome for c in categorias}
    return {
        "restaurante": restaurante.nome,
        "slug": restaurante.slug,
        "descricao": restaurante.descricao,
        "telefone": restaurante.telefone,
        "endereco": restaurante.endereco,
        "categorias": [
            {"id": c.id, "nome": c.nome, "ordem": c.ordem} for c in categorias
        ],
        "itens": [
            {
                "id": i.id,
                "categoria_id": i.categoria_id,
                "categoria_nome": nomes_categorias.get(i.categoria_id, ""),
                "nome": i.nome,
                "descricao": i.descricao,
                "preco": str(i.preco),
                "ingredientes": i.ingredientes,
                "tipo_3d": i.tipo_3d,
                "ativo": i.ativo,
            }
            for i in itens
        ],
    }


@router.get("/{slug}", response_model=PublicMenuOut)
def cardapio_publico(
    slug: str,
    db: Session = Depends(get_db),
    busca: str = Query(default="", max_length=120),
) -> dict[str, object]:
    restaurante = db.scalar(select(Restaurant).where(Restaurant.slug == slug))
    if restaurante is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Restaurante nao encontrado")
    if not busca:
        cacheado = cache_get_json(menu_cache_key(slug))
        if cacheado is not None:
            return cacheado
    menu = _monta_menu(db, restaurante, busca)
    if not busca:
        cache_set_json(menu_cache_key(slug), menu)
    return menu

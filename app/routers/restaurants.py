"""Perfil do restaurante autenticado."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.cache import cache_invalida, menu_cache_key
from app.database import get_db
from app.deps import restaurante_atual
from app.models import Restaurant
from app.schemas import RestaurantOut, RestaurantUpdateIn

router = APIRouter(prefix="/api/restaurante", tags=["restaurante"])


@router.get("/me", response_model=RestaurantOut)
def meu_perfil(restaurante: Restaurant = Depends(restaurante_atual)) -> Restaurant:
    return restaurante


@router.put("/me", response_model=RestaurantOut)
def atualiza_perfil(
    dados: RestaurantUpdateIn,
    restaurante: Restaurant = Depends(restaurante_atual),
    db: Session = Depends(get_db),
) -> Restaurant:
    for campo, valor in dados.model_dump(exclude_unset=True).items():
        setattr(restaurante, campo, valor)
    db.commit()
    db.refresh(restaurante)
    cache_invalida(menu_cache_key(restaurante.slug))
    return restaurante

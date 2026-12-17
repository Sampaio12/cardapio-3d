"""Registro e login de restaurantes."""

from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import checa_rate_limit_login
from app.models import Restaurant
from app.schemas import LoginIn, RegisterIn, RestaurantOut, TokenOut, slugify
from app.security import criar_token, hash_senha, verifica_senha

logger = logging.getLogger("cardapio3d.auth")
router = APIRouter(prefix="/api/auth", tags=["auth"])


def _slug_unico(db: Session, base: str) -> str:
    slug = base
    sufixo = 2
    while db.scalar(select(Restaurant).where(Restaurant.slug == slug)) is not None:
        slug = f"{base}-{sufixo}"
        sufixo += 1
    return slug


@router.post("/register", response_model=RestaurantOut, status_code=status.HTTP_201_CREATED)
def register(dados: RegisterIn, db: Session = Depends(get_db)) -> Restaurant:
    existente = db.scalar(select(Restaurant).where(Restaurant.email == dados.email.lower()))
    if existente is not None:
        raise HTTPException(status.HTTP_409_CONFLICT, "E-mail ja cadastrado")
    restaurante = Restaurant(
        nome=dados.nome,
        slug=_slug_unico(db, slugify(dados.nome)),
        email=dados.email.lower(),
        senha_hash=hash_senha(dados.senha),
        papel="admin",
        descricao=dados.descricao,
        telefone=dados.telefone,
        endereco=dados.endereco,
    )
    db.add(restaurante)
    db.commit()
    db.refresh(restaurante)
    logger.info("restaurante registrado slug=%s", restaurante.slug)
    return restaurante


@router.post("/login", response_model=TokenOut)
def login(
    dados: LoginIn,
    request: Request,
    _limite: None = Depends(checa_rate_limit_login),
    db: Session = Depends(get_db),
) -> TokenOut:
    restaurante = db.scalar(select(Restaurant).where(Restaurant.email == dados.email.lower()))
    if restaurante is None or not verifica_senha(dados.senha, restaurante.senha_hash):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Credenciais invalidas")
    token = criar_token(sub=str(restaurante.id), papel=restaurante.papel)
    return TokenOut(access_token=token)

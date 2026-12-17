"""Dependências: autenticação JWT, RBAC e rate limiting simples do login."""

from __future__ import annotations

import time
from collections import defaultdict

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import Restaurant
from app.security import decodificar_token

bearer = HTTPBearer(auto_error=False)

# Rate limit em memória: ip -> timestamps das tentativas recentes de login.
_tentativas: dict[str, list[float]] = defaultdict(list)


def checa_rate_limit_login(request: Request) -> None:
    ip = request.client.host if request.client else "desconhecido"
    agora = time.time()
    janela = settings.login_rate_limit_window_seconds
    recentes = [t for t in _tentativas[ip] if agora - t < janela]
    if len(recentes) >= settings.login_rate_limit_attempts:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Muitas tentativas de login. Tente novamente em instantes.",
        )
    recentes.append(agora)
    _tentativas[ip] = recentes


def restaurante_atual(
    credenciais: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> Restaurant:
    if credenciais is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Token ausente")
    payload = decodificar_token(credenciais.credentials)
    if payload is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Token invalido ou expirado")
    restaurante = db.get(Restaurant, int(payload["sub"]))
    if restaurante is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Usuario nao encontrado")
    return restaurante


def requer_admin(restaurante: Restaurant = Depends(restaurante_atual)) -> Restaurant:
    """RBAC: apenas o papel `admin` (dono) pode escrever no próprio cardápio."""
    if restaurante.papel != "admin":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Permissao insuficiente")
    return restaurante

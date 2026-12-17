"""Hash de senha (Argon2 via pwdlib) e JWT HS256 implementado com a stdlib.

JWT manual: cabeçalho.payload.assinatura em base64url, HMAC-SHA256 verificado com
compare_digest e expiração obrigatória (ADR 0002).
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import time
from typing import Any

from pwdlib import PasswordHash

from app.config import settings

_password_hash = PasswordHash.recommended()  # Argon2id


def hash_senha(senha: str) -> str:
    return _password_hash.hash(senha)


def verifica_senha(senha: str, hashed: str) -> bool:
    try:
        return _password_hash.verify(senha, hashed)
    except Exception:
        return False


def _b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(data: str) -> bytes:
    pad = "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode(data + pad)


def criar_token(sub: str, papel: str) -> str:
    agora = int(time.time())
    header = {"alg": "HS256", "typ": "JWT"}
    payload = {
        "sub": sub,
        "papel": papel,
        "iat": agora,
        "exp": agora + settings.access_token_expire_minutes * 60,
    }
    seg_header = _b64url(json.dumps(header, separators=(",", ":")).encode())
    seg_payload = _b64url(json.dumps(payload, separators=(",", ":")).encode())
    assinatura = hmac.new(
        settings.effective_secret_key.encode(),
        f"{seg_header}.{seg_payload}".encode(),
        hashlib.sha256,
    ).digest()
    return f"{seg_header}.{seg_payload}.{_b64url(assinatura)}"


def decodificar_token(token: str) -> dict[str, Any] | None:
    try:
        seg_header, seg_payload, seg_assinatura = token.split(".")
        esperado = hmac.new(
            settings.effective_secret_key.encode(),
            f"{seg_header}.{seg_payload}".encode(),
            hashlib.sha256,
        ).digest()
        if not hmac.compare_digest(esperado, _b64url_decode(seg_assinatura)):
            return None
        payload: dict[str, Any] = json.loads(_b64url_decode(seg_payload))
        if int(payload.get("exp", 0)) < int(time.time()):
            return None
        return payload
    except Exception:
        return None

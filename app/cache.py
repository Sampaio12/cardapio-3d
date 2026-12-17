"""Cache do cardápio público: Redis se configurado/disponível, senão memória."""

from __future__ import annotations

import json
import logging
import time
from typing import Any

from app.config import settings

logger = logging.getLogger("cardapio3d.cache")


class MemoryCache:
    def __init__(self) -> None:
        self._data: dict[str, tuple[float, str]] = {}

    def get(self, key: str) -> str | None:
        item = self._data.get(key)
        if item is None:
            return None
        expira, valor = item
        if expira < time.time():
            self._data.pop(key, None)
            return None
        return valor

    def set(self, key: str, valor: str, ttl: int) -> None:
        self._data[key] = (time.time() + ttl, valor)

    def delete(self, key: str) -> None:
        self._data.pop(key, None)


_memory = MemoryCache()
_redis_client: Any = None
_redis_checked = False


def _get_redis() -> Any:
    global _redis_client, _redis_checked
    if _redis_checked:
        return _redis_client
    _redis_checked = True
    if not settings.redis_url:
        return None
    try:
        import redis

        client = redis.Redis.from_url(
            settings.redis_url, socket_connect_timeout=1, socket_timeout=1
        )
        client.ping()
        _redis_client = client
        logger.info("cache: usando Redis")
    except Exception as exc:  # Redis indisponível: cai para memória sem quebrar a API
        logger.warning("cache: Redis indisponivel (%s); usando memoria", exc.__class__.__name__)
        _redis_client = None
    return _redis_client


def cache_get_json(key: str) -> dict[str, Any] | None:
    client = _get_redis()
    raw: str | bytes | None
    if client is not None:
        raw = client.get(key)
        if isinstance(raw, bytes):
            raw = raw.decode("utf-8")
    else:
        raw = _memory.get(key)
    if raw is None:
        return None
    try:
        parsed: dict[str, Any] = json.loads(raw)
        return parsed
    except json.JSONDecodeError:
        return None


def cache_set_json(key: str, valor: dict[str, Any]) -> None:
    raw = json.dumps(valor, ensure_ascii=False)
    client = _get_redis()
    if client is not None:
        client.setex(key, settings.cache_ttl_seconds, raw)
    else:
        _memory.set(key, raw, settings.cache_ttl_seconds)


def cache_invalida(key: str) -> None:
    client = _get_redis()
    if client is not None:
        client.delete(key)
    _memory.delete(key)


def menu_cache_key(slug: str) -> str:
    return f"menu:{slug}"

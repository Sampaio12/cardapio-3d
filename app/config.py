"""Configuração por variáveis de ambiente (nenhum segredo no código)."""

from __future__ import annotations

import logging
import secrets

from pydantic_settings import BaseSettings, SettingsConfigDict

logger = logging.getLogger("cardapio3d.config")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Cardápio 3D"
    environment: str = "dev"
    database_url: str = "sqlite:///./cardapio.db"
    secret_key: str = ""
    access_token_expire_minutes: int = 60 * 24
    cors_origins: str = "http://localhost:8000,http://127.0.0.1:8000"
    redis_url: str = ""
    cache_ttl_seconds: int = 60
    login_rate_limit_attempts: int = 5
    login_rate_limit_window_seconds: int = 60

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def effective_secret_key(self) -> str:
        """Sem SECRET_KEY no ambiente, gera uma efêmera (dev) e avisa no log."""
        if self.secret_key:
            return self.secret_key
        global _ephemeral_key
        if _ephemeral_key is None:
            _ephemeral_key = secrets.token_urlsafe(48)
            logger.warning(
                "SECRET_KEY nao definida: usando chave efemera de desenvolvimento. "
                "Defina SECRET_KEY em producao."
            )
        return _ephemeral_key


_ephemeral_key: str | None = None

settings = Settings()

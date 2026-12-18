"""Aplicação FastAPI do Cardápio 3D: API + páginas web (pública 3D e admin)."""

from __future__ import annotations

import logging
import time
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

from app.config import settings
from app.database import Base, engine
from app.routers import auth, categories, health, items, public, restaurants

logging.basicConfig(
    level=logging.INFO,
    format='{"ts":"%(asctime)s","nivel":"%(levelname)s","modulo":"%(name)s","msg":"%(message)s"}',
)
logger = logging.getLogger("cardapio3d")

WEB_DIR = Path(__file__).parent / "web"

# CSP: tudo é servido da própria origem (Three.js vendorizado em web/vendor/);
# o script inline da página pública é a única exceção.
CSP = (
    "default-src 'self'; "
    "script-src 'self' 'unsafe-inline'; "
    "style-src 'self' 'unsafe-inline'; "
    "img-src 'self' data:; "
    "connect-src 'self'; "
    "frame-ancestors 'none'; "
    "base-uri 'self'"
)


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        inicio = time.time()
        response = await call_next(request)
        response.headers["Content-Security-Policy"] = CSP
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
        if settings.environment == "prod":
            response.headers["Strict-Transport-Security"] = "max-age=63072000; includeSubDomains"
        logger.info(
            "%s %s -> %s (%.0fms)",
            request.method,
            request.url.path,
            response.status_code,
            (time.time() - inicio) * 1000,
        )
        return response


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    # Dev/SQLite: cria as tabelas sem migração. Produção usa Alembic (ver migrations/).
    Base.metadata.create_all(bind=engine)
    logger.info("Cardapio 3D iniciado (ambiente=%s)", settings.environment)
    yield


app = FastAPI(title=settings.app_name, version="1.1.0", lifespan=lifespan)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.exception_handler(Exception)
async def erro_generico(_request: Request, exc: Exception) -> JSONResponse:
    """Nunca vaza stack trace para o cliente (OWASP)."""
    logger.exception("erro interno: %s", exc)
    return JSONResponse(status_code=500, content={"detail": "Erro interno do servidor"})


app.include_router(health.router)
app.include_router(auth.router)
app.include_router(restaurants.router)
app.include_router(categories.router)
app.include_router(items.router)
app.include_router(public.router)



# Three.js 0.160.0 vendorizado (MIT): o cardápio não depende de CDN externo.
app.mount("/vendor", StaticFiles(directory=WEB_DIR / "vendor"), name="vendor")

@app.get("/", response_class=HTMLResponse)
def raiz() -> str:
    return (WEB_DIR / "index.html").read_text(encoding="utf-8")


@app.get("/cardapio/{slug}", response_class=HTMLResponse)
def pagina_cardapio(slug: str) -> str:
    html = (WEB_DIR / "menu.html").read_text(encoding="utf-8")
    return html.replace("__SLUG__", slug)


@app.get("/admin", response_class=HTMLResponse)
def pagina_admin() -> str:
    return (WEB_DIR / "admin.html").read_text(encoding="utf-8")

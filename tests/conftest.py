"""Fixtures: banco SQLite temporário, cliente HTTP e fábrica de restaurantes."""

from __future__ import annotations

import os
import pathlib

# Ambiente de teste definido ANTES de importar a aplicação.
os.environ["DATABASE_URL"] = "sqlite:///./test_cardapio.db"
os.environ["SECRET_KEY"] = "chave-de-teste-apenas-para-pytest"
os.environ["ENVIRONMENT"] = "test"

import pytest
from fastapi.testclient import TestClient

from app import deps
from app.database import Base, engine
from app.main import app


@pytest.fixture(scope="session", autouse=True)
def _banco():
    db_path = pathlib.Path("test_cardapio.db")
    if db_path.exists():
        db_path.unlink()
    Base.metadata.create_all(bind=engine)
    yield
    if db_path.exists():
        db_path.unlink()


@pytest.fixture(autouse=True)
def _limpa_rate_limit():
    deps._tentativas.clear()
    yield
    deps._tentativas.clear()


@pytest.fixture()
def client() -> TestClient:
    return TestClient(app)


_contador = {"n": 0}


def _novo_restaurante(client: TestClient, nome: str = "Cantina") -> dict:
    _contador["n"] += 1
    n = _contador["n"]
    email = f"dono{n}@exemplo.com"
    r = client.post(
        "/api/auth/register",
        json={"nome": f"{nome} {n}", "email": email, "senha": "senha-forte-123"},
    )
    assert r.status_code == 201, r.text
    login = client.post("/api/auth/login", json={"email": email, "senha": "senha-forte-123"})
    assert login.status_code == 200, login.text
    return {"dados": r.json(), "token": login.json()["access_token"], "email": email}


@pytest.fixture()
def restaurante(client: TestClient) -> dict:
    return _novo_restaurante(client)


@pytest.fixture()
def outro_restaurante(client: TestClient) -> dict:
    return _novo_restaurante(client, nome="Outro")


def auth_headers(restaurante: dict) -> dict:
    return {"Authorization": f"Bearer {restaurante['token']}"}

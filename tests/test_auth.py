"""Testes de autenticação e RBAC."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.database import SessionLocal
from app.models import Restaurant
from tests.conftest import auth_headers


def test_registro_cria_restaurante_com_slug(client: TestClient) -> None:
    r = client.post(
        "/api/auth/register",
        json={"nome": "Pizzaria do Bairro", "email": "a@b.com", "senha": "senha-forte-123"},
    )
    assert r.status_code == 201
    corpo = r.json()
    assert corpo["slug"] == "pizzaria-do-bairro"
    assert corpo["papel"] == "admin"
    assert "senha" not in corpo and "senha_hash" not in corpo


def test_registro_email_duplicado_da_409(client: TestClient, restaurante: dict) -> None:
    r = client.post(
        "/api/auth/register",
        json={"nome": "Clone", "email": restaurante["email"], "senha": "senha-forte-123"},
    )
    assert r.status_code == 409


def test_registro_senha_curta_da_422(client: TestClient) -> None:
    r = client.post(
        "/api/auth/register",
        json={"nome": "Fraco", "email": "fraco@b.com", "senha": "123"},
    )
    assert r.status_code == 422


def test_login_ok_e_perfil(client: TestClient, restaurante: dict) -> None:
    r = client.get("/api/restaurante/me", headers=auth_headers(restaurante))
    assert r.status_code == 200
    assert r.json()["email"] == restaurante["email"]


def test_login_senha_errada_da_401(client: TestClient, restaurante: dict) -> None:
    r = client.post(
        "/api/auth/login", json={"email": restaurante["email"], "senha": "errada-123"}
    )
    assert r.status_code == 401


def test_sem_token_da_401(client: TestClient) -> None:
    assert client.get("/api/restaurante/me").status_code == 401
    assert client.get("/api/categorias").status_code == 401


def test_token_invalido_da_401(client: TestClient) -> None:
    r = client.get(
        "/api/restaurante/me", headers={"Authorization": "Bearer token.lixo.aqui"}
    )
    assert r.status_code == 401


def test_rbac_papel_nao_admin_da_403(client: TestClient, restaurante: dict) -> None:
    db = SessionLocal()
    try:
        dono = db.get(Restaurant, restaurante["dados"]["id"])
        assert dono is not None
        dono.papel = "leitor"
        db.commit()
    finally:
        db.close()
    r = client.post(
        "/api/categorias", json={"nome": "Lanches"}, headers=auth_headers(restaurante)
    )
    assert r.status_code == 403


def test_atualiza_perfil(client: TestClient, restaurante: dict) -> None:
    r = client.put(
        "/api/restaurante/me",
        json={"telefone": "61 99999-0000", "endereco": "Rua A, 123"},
        headers=auth_headers(restaurante),
    )
    assert r.status_code == 200
    assert r.json()["telefone"] == "61 99999-0000"

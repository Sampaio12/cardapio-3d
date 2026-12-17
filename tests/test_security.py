"""Testes de segurança (OWASP): headers, rate limit, sem vazamento de erros."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app import deps


def test_headers_de_seguranca(client: TestClient) -> None:
    r = client.get("/health")
    assert r.headers["X-Content-Type-Options"] == "nosniff"
    assert r.headers["X-Frame-Options"] == "DENY"
    assert "Content-Security-Policy" in r.headers
    assert "default-src 'self'" in r.headers["Content-Security-Policy"]
    assert r.headers["Referrer-Policy"] == "no-referrer"


def test_rate_limit_no_login(client: TestClient, restaurante: dict) -> None:
    deps._tentativas.clear()  # ignora o login da fixture; mede só este teste
    for _ in range(5):
        r = client.post(
            "/api/auth/login",
            json={"email": restaurante["email"], "senha": "errada-123"},
        )
        assert r.status_code == 401
    r = client.post(
        "/api/auth/login",
        json={"email": restaurante["email"], "senha": "errada-123"},
    )
    assert r.status_code == 429


def test_erro_404_sem_stack_trace(client: TestClient) -> None:
    r = client.get("/api/publico/inexistente")
    assert r.status_code == 404
    assert "Traceback" not in r.text


def test_validacao_de_entrada(client: TestClient) -> None:
    # E-mail malformado e nome curto são rejeitados pelo Pydantic (422).
    r = client.post(
        "/api/auth/register",
        json={"nome": "X", "email": "nao-e-email", "senha": "senha-forte-123"},
    )
    assert r.status_code == 422

"""Testes de propriedade com Hypothesis."""

from __future__ import annotations

from decimal import Decimal

from fastapi.testclient import TestClient
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

from app.schemas import slugify, validate_slug
from app.security import criar_token, decodificar_token
from tests.conftest import auth_headers
from tests.test_crud import _categoria

precos_validos = st.decimals(
    min_value=Decimal("0.01"), max_value=Decimal("9999.99"), places=2, allow_nan=False
)


@given(st.text(min_size=1, max_size=60))
@settings(max_examples=60)
def test_propriedade_slugify_sempre_slug_valido(texto: str) -> None:
    slug = slugify(texto)
    assert validate_slug(slug)
    assert slugify(slug) == slug  # idempotente


@given(st.text(min_size=1, max_size=30), st.sampled_from(["admin", "leitor"]))
@settings(max_examples=40)
def test_propriedade_token_roundtrip(sub: str, papel: str) -> None:
    if not sub.isdigit():
        sub = str(abs(hash(sub)) % 100000)
    token = criar_token(sub=sub, papel=papel)
    payload = decodificar_token(token)
    assert payload is not None
    assert payload["sub"] == sub and payload["papel"] == papel


@given(precos_validos)
@settings(
    max_examples=25, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture]
)
def test_propriedade_preco_roundtrip_no_item(
    client: TestClient, restaurante: dict, preco: Decimal
) -> None:
    cat = _categoria(client, restaurante)
    r = client.post(
        "/api/itens",
        json={
            "categoria_id": cat["id"],
            "nome": "Item Propriedade",
            "preco": str(preco),
            "tipo_3d": "pizza",
        },
        headers=auth_headers(restaurante),
    )
    assert r.status_code == 201, r.text
    assert Decimal(r.json()["preco"]) == preco


@given(st.decimals(max_value=Decimal("0"), allow_nan=False))
@settings(
    max_examples=15, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture]
)
def test_propriedade_preco_nao_positivo_sempre_rejeitado(
    client: TestClient, restaurante: dict, preco: Decimal
) -> None:
    cat = _categoria(client, restaurante)
    r = client.post(
        "/api/itens",
        json={
            "categoria_id": cat["id"],
            "nome": "Item Invalido",
            "preco": str(preco),
            "tipo_3d": "pizza",
        },
        headers=auth_headers(restaurante),
    )
    assert r.status_code == 422

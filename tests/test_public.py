"""Testes do cardápio público e das páginas web."""

from __future__ import annotations

from fastapi.testclient import TestClient

from tests.test_crud import _categoria, _item


def _monta_cardapio(client: TestClient, restaurante: dict) -> str:
    cat = _categoria(client, restaurante)
    _item(client, restaurante, cat["id"])
    _item(
        client,
        restaurante,
        cat["id"],
        nome="Pizza Margherita",
        preco="49.90",
        tipo_3d="pizza",
    )
    _item(
        client,
        restaurante,
        cat["id"],
        nome="Item Oculto",
        preco="9.90",
        tipo_3d="bebida",
        ativo=False,
    )
    return restaurante["dados"]["slug"]


def test_cardapio_publico_sem_auth(client: TestClient, restaurante: dict) -> None:
    slug = _monta_cardapio(client, restaurante)
    r = client.get(f"/api/publico/{slug}")
    assert r.status_code == 200
    menu = r.json()
    assert menu["slug"] == slug
    nomes = [i["nome"] for i in menu["itens"]]
    assert "X-Burger da Casa" in nomes and "Pizza Margherita" in nomes
    assert "Item Oculto" not in nomes  # item inativo não aparece ao público
    assert menu["itens"][0]["categoria_nome"] == "Lanches"


def test_cardapio_publico_slug_inexistente_da_404(client: TestClient) -> None:
    assert client.get("/api/publico/nao-existe").status_code == 404


def test_cardapio_publico_busca(client: TestClient, restaurante: dict) -> None:
    slug = _monta_cardapio(client, restaurante)
    r = client.get(f"/api/publico/{slug}", params={"busca": "pizza"})
    assert r.status_code == 200
    assert [i["nome"] for i in r.json()["itens"]] == ["Pizza Margherita"]


def test_pagina_publica_tem_visualizador_3d(client: TestClient, restaurante: dict) -> None:
    slug = restaurante["dados"]["slug"]
    r = client.get(f"/cardapio/{slug}")
    assert r.status_code == 200
    assert "three" in r.text and "OrbitControls" in r.text
    assert slug in r.text


def test_paginas_admin_e_raiz(client: TestClient) -> None:
    assert client.get("/admin").status_code == 200
    assert client.get("/").status_code == 200


def test_health_e_ready(client: TestClient) -> None:
    assert client.get("/health").json() == {"status": "ok"}
    r = client.get("/ready")
    assert r.status_code == 200 and r.json()["database"] == "ok"


def test_threejs_vendorizado_sem_cdn(client: TestClient, restaurante: dict) -> None:
    """v1.1: o visualizador 3D não pode depender de CDN externo."""
    slug = restaurante["dados"]["slug"]
    pagina = client.get(f"/cardapio/{slug}")
    assert "unpkg" not in pagina.text
    assert "/vendor/three.module.js" in pagina.text
    assert "https://unpkg.com" not in pagina.headers["Content-Security-Policy"]
    for caminho in ("/vendor/three.module.js", "/vendor/controls/OrbitControls.js"):
        r = client.get(caminho)
        assert r.status_code == 200
        assert "javascript" in r.headers["content-type"]

"""Testes de CRUD de categorias e itens, com isolamento entre donos."""

from __future__ import annotations

from fastapi.testclient import TestClient

from tests.conftest import auth_headers


def _categoria(client: TestClient, restaurante: dict, nome: str = "Lanches") -> dict:
    r = client.post(
        "/api/categorias", json={"nome": nome, "ordem": 1}, headers=auth_headers(restaurante)
    )
    assert r.status_code == 201, r.text
    return r.json()


def _item(client: TestClient, restaurante: dict, categoria_id: int, **kw) -> dict:
    payload = {
        "categoria_id": categoria_id,
        "nome": "X-Burger da Casa",
        "descricao": "Burger artesanal",
        "preco": "32.90",
        "ingredientes": "pao, carne 180g, queijo",
        "tipo_3d": "burger",
        "ativo": True,
    }
    payload.update(kw)
    r = client.post("/api/itens", json=payload, headers=auth_headers(restaurante))
    assert r.status_code == 201, r.text
    return r.json()


def test_crud_categoria_completo(client: TestClient, restaurante: dict) -> None:
    cat = _categoria(client, restaurante)
    lista = client.get("/api/categorias", headers=auth_headers(restaurante))
    assert [c["id"] for c in lista.json()] == [cat["id"]]

    r = client.put(
        f"/api/categorias/{cat['id']}",
        json={"nome": "Lanches Premium", "ordem": 2},
        headers=auth_headers(restaurante),
    )
    assert r.status_code == 200 and r.json()["nome"] == "Lanches Premium"

    r = client.delete(f"/api/categorias/{cat['id']}", headers=auth_headers(restaurante))
    assert r.status_code == 204
    assert client.get("/api/categorias", headers=auth_headers(restaurante)).json() == []


def test_crud_item_completo(client: TestClient, restaurante: dict) -> None:
    cat = _categoria(client, restaurante)
    item = _item(client, restaurante, cat["id"])
    assert item["preco"] == "32.90"

    r = client.put(
        f"/api/itens/{item['id']}",
        json={
            "categoria_id": cat["id"],
            "nome": "X-Burger Duplo",
            "descricao": "Duas carnes",
            "preco": "42.50",
            "ingredientes": "pao, 2x carne, queijo",
            "tipo_3d": "burger",
            "ativo": True,
        },
        headers=auth_headers(restaurante),
    )
    assert r.status_code == 200 and r.json()["nome"] == "X-Burger Duplo"

    r = client.delete(f"/api/itens/{item['id']}", headers=auth_headers(restaurante))
    assert r.status_code == 204
    assert client.get("/api/itens", headers=auth_headers(restaurante)).json() == []


def test_item_tipo_3d_invalido_da_422(client: TestClient, restaurante: dict) -> None:
    cat = _categoria(client, restaurante)
    r = client.post(
        "/api/itens",
        json={"categoria_id": cat["id"], "nome": "X", "preco": "10.00", "tipo_3d": "sushi"},
        headers=auth_headers(restaurante),
    )
    assert r.status_code == 422


def test_item_preco_negativo_da_422(client: TestClient, restaurante: dict) -> None:
    cat = _categoria(client, restaurante)
    r = client.post(
        "/api/itens",
        json={"categoria_id": cat["id"], "nome": "X", "preco": "-5.00", "tipo_3d": "pizza"},
        headers=auth_headers(restaurante),
    )
    assert r.status_code == 422


def test_item_categoria_de_outro_da_422(
    client: TestClient, restaurante: dict, outro_restaurante: dict
) -> None:
    cat_alheia = _categoria(client, outro_restaurante)
    r = client.post(
        "/api/itens",
        json={"categoria_id": cat_alheia["id"], "nome": "X", "preco": "10.00"},
        headers=auth_headers(restaurante),
    )
    assert r.status_code == 422


def test_isolamento_entre_donos(
    client: TestClient, restaurante: dict, outro_restaurante: dict
) -> None:
    cat = _categoria(client, restaurante)
    item = _item(client, restaurante, cat["id"])

    # O outro dono não vê nem altera nada do primeiro (404, sem vazar existência).
    assert client.get("/api/categorias", headers=auth_headers(outro_restaurante)).json() == []
    assert client.get("/api/itens", headers=auth_headers(outro_restaurante)).json() == []
    r = client.put(
        f"/api/categorias/{cat['id']}",
        json={"nome": "Invasao", "ordem": 0},
        headers=auth_headers(outro_restaurante),
    )
    assert r.status_code == 404
    r = client.delete(f"/api/itens/{item['id']}", headers=auth_headers(outro_restaurante))
    assert r.status_code == 404

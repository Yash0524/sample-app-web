"""Unit tests for the Flask task API."""

from __future__ import annotations

import pytest
from flask.testing import FlaskClient

from app import create_app


@pytest.fixture
def client() -> FlaskClient:
    app = create_app()
    app.config["TESTING"] = True
    return app.test_client()


def test_health(client: FlaskClient) -> None:
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json() == {"status": "ok"}


def test_create_and_list_items(client: FlaskClient) -> None:
    empty = client.get("/items")
    assert empty.status_code == 200
    assert empty.get_json() == {"items": [], "count": 0}

    created = client.post("/items", json={"title": "  Write tests  "})
    assert created.status_code == 201
    assert created.get_json() == {"id": 1, "title": "Write tests", "done": False}

    listed = client.get("/items")
    assert listed.status_code == 200
    assert listed.get_json()["count"] == 1


def test_create_rejects_invalid_title(client: FlaskClient) -> None:
    for payload in ({}, {"title": ""}, {"title": "   "}, {"title": 123}):
        resp = client.post("/items", json=payload)
        assert resp.status_code == 400


def test_get_update_delete_lifecycle(client: FlaskClient) -> None:
    client.post("/items", json={"title": "Deploy"})

    fetched = client.get("/items/1")
    assert fetched.status_code == 200
    assert fetched.get_json()["title"] == "Deploy"

    updated = client.patch("/items/1", json={"done": True, "title": "Ship"})
    assert updated.status_code == 200
    assert updated.get_json() == {"id": 1, "title": "Ship", "done": True}

    deleted = client.delete("/items/1")
    assert deleted.status_code == 200
    assert deleted.get_json() == {"deleted": 1}

    assert client.get("/items/1").status_code == 404


def test_missing_item_returns_404(client: FlaskClient) -> None:
    assert client.get("/items/99").status_code == 404
    assert client.patch("/items/99", json={"done": True}).status_code == 404
    assert client.delete("/items/99").status_code == 404


def test_update_rejects_empty_title(client: FlaskClient) -> None:
    client.post("/items", json={"title": "Check CI"})
    resp = client.patch("/items/1", json={"title": "   "})
    assert resp.status_code == 400

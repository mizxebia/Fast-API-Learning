from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.api.v1.documents import _DOCUMENTS
from app.main import create_app


@pytest.fixture(autouse=True)
def clear_documents() -> Iterator[None]:
    _DOCUMENTS.clear()
    yield
    _DOCUMENTS.clear()


@pytest.fixture
def client() -> TestClient:
    return TestClient(create_app())


def test_create_and_get_document(client: TestClient) -> None:
    response = client.post(
        "/api/v1/documents",
        json={"title": "  FastAPI Notes  ", "content": "Async APIs", "tags": ["api"]},
    )

    assert response.status_code == 201
    created = response.json()
    assert created["title"] == "FastAPI Notes"
    assert created["content"] == "Async APIs"
    assert created["tags"] == ["api"]

    fetched = client.get(f"/api/v1/documents/{created['id']}")
    assert fetched.status_code == 200
    assert fetched.json()["id"] == created["id"]


def test_list_documents_pagination(client: TestClient) -> None:
    for i in range(3):
        client.post(
            "/api/v1/documents",
            json={"title": f"Doc {i}", "content": f"Body {i}"},
        )

    response = client.get("/api/v1/documents?limit=2&offset=1")

    assert response.status_code == 200
    titles = [item["title"] for item in response.json()]
    assert titles == ["Doc 1", "Doc 2"]


def test_patch_updates_only_provided_fields(client: TestClient) -> None:
    created = client.post(
        "/api/v1/documents",
        json={"title": "Old", "content": "Keep me", "tags": ["v1"]},
    ).json()

    response = client.patch(
        f"/api/v1/documents/{created['id']}",
        json={"title": "New"},
    )

    assert response.status_code == 200
    updated = response.json()
    assert updated["title"] == "New"
    assert updated["content"] == "Keep me"
    assert updated["tags"] == ["v1"]


def test_delete_document_and_404_after(client: TestClient) -> None:
    created = client.post(
        "/api/v1/documents",
        json={"title": "Temp", "content": "Delete me"},
    ).json()

    deleted = client.delete(f"/api/v1/documents/{created['id']}")
    assert deleted.status_code == 204

    missing = client.get(f"/api/v1/documents/{created['id']}")
    assert missing.status_code == 404


def test_rejects_extra_fields_and_whitespace_only(client: TestClient) -> None:
    extra_resp = client.post(
        "/api/v1/documents",
        json={"title": "Ok", "content": "Ok", "unexpected": True},
    )
    assert extra_resp.status_code == 422

    blank_resp = client.post(
        "/api/v1/documents",
        json={"title": "   ", "content": "Valid"},
    )
    assert blank_resp.status_code == 422

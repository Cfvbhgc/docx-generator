"""E2E-тесты HTTP-слоя: полный путь фронтенда — от списка шаблонов до скачивания."""

from __future__ import annotations

import io
import zipfile

import pytest
from fastapi.testclient import TestClient

from app.generation.store import DOCX_MIME
from app.main import app


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def payload():
    return {
        "documents": ["contract", "invoice", "act"],
        "buyer": {"name": 'ООО «Ромашка»', "inn": "7809876543"},
        "deal": {
            "subject": "разработка сайта",
            "items": [
                {"name": "Дизайн", "quantity": "1", "unit": "усл.", "price": "85000"},
                {"name": "Вёрстка", "quantity": "2", "unit": "час", "price": "3500"},
            ],
        },
    }


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_list_templates(client):
    resp = client.get("/api/templates")
    assert resp.status_code == 200
    ids = {t["id"] for t in resp.json()}
    assert ids == {"contract", "invoice", "act"}


def test_default_seller(client):
    resp = client.get("/api/default-seller")
    assert resp.status_code == 200
    assert resp.json()["name"]


def test_generate_and_download_flow(client, payload):
    resp = client.post("/api/generate", json=payload)
    assert resp.status_code == 200
    data = resp.json()

    assert len(data["documents"]) == 3
    assert data["total"] == "92000.00"
    assert data["total_in_words"] == "Девяносто две тысячи рублей 00 копеек"

    # Каждый документ скачивается как валидный .docx.
    for doc in data["documents"]:
        assert doc["size"] > 5000
        file_resp = client.get(doc["download_url"])
        assert file_resp.status_code == 200
        assert file_resp.headers["content-type"] == DOCX_MIME
        assert file_resp.headers["content-disposition"].startswith("attachment; filename*=UTF-8''")
        assert file_resp.content[:2] == b"PK"  # zip-сигнатура office open xml

    # Весь пакет одним zip.
    zip_resp = client.get(data["zip_url"])
    assert zip_resp.status_code == 200
    archive = zipfile.ZipFile(io.BytesIO(zip_resp.content))
    assert len(archive.namelist()) == 3


def test_generate_rejects_unknown_template(client, payload):
    payload["documents"] = ["contract", "выдуманный"]
    resp = client.post("/api/generate", json=payload)
    assert resp.status_code == 400


def test_generate_validation_error_on_empty_items(client, payload):
    payload["deal"]["items"] = []
    resp = client.post("/api/generate", json=payload)
    assert resp.status_code == 422


def test_download_missing_package_404(client):
    resp = client.get("/api/download/deadbeef/whatever.docx")
    assert resp.status_code == 404

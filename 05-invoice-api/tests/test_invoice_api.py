import sqlite3
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

API_DIR = Path(__file__).resolve().parent.parent
if str(API_DIR) not in sys.path:
    sys.path.insert(0, str(API_DIR))

import database  # noqa: E402
import main  # noqa: E402
import pdf_generator  # noqa: E402


@pytest.fixture()
def client(tmp_path, monkeypatch):
    db_file = tmp_path / "test_invoices.db"
    pdf_dir = tmp_path / "invoices"
    pdf_dir.mkdir()

    monkeypatch.setattr(database, "DB_PATH", db_file)
    monkeypatch.setattr(pdf_generator, "invoice_dir", pdf_dir)
    database.init_db()

    return TestClient(main.app)


def test_health_check(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_create_and_read_multiple_invoices_preserves_line_item_fk(client):
    first = client.post(
        "/invoices",
        json={
            "client_name": "Kestrel Nova",
            "items": [
                {"description": "API Design", "quantity": 2, "unit_price": 150.0},
                {"description": "SQLite Schema", "quantity": 1, "unit_price": 100.0},
            ],
        },
    )
    assert first.status_code == 201
    first_id = first.json()["id"]

    # Second invoice checks that line_items are queried by invoice_id, not row id
    second = client.post(
        "/invoices",
        json={
            "client_name": "Atlas Labs",
            "items": [
                {"description": "PDF Renderer", "quantity": 3, "unit_price": 75.5},
            ],
        },
    )
    assert second.status_code == 201
    second_id = second.json()["id"]
    assert second_id != first_id

    fetched = client.get(f"/invoices/{second_id}")
    assert fetched.status_code == 200
    body = fetched.json()
    assert body["id"] == second_id
    assert body["client_name"] == "Atlas Labs"
    assert body["status"] == "unpaid"
    assert len(body["items"]) == 1
    assert body["items"][0]["description"] == "PDF Renderer"
    assert body["items"][0]["quantity"] == 3
    assert body["items"][0]["unit_price"] == 75.5


def test_missing_invoice_returns_404(client):
    assert client.get("/invoices/9999").status_code == 404
    assert client.get("/invoices/9999/pdf").status_code == 404


@pytest.mark.parametrize(
    "payload",
    [
        {"client_name": "", "items": [{"description": "Item", "quantity": 1, "unit_price": 10}]},
        {"client_name": "Valid", "items": []},
        {"client_name": "Valid", "items": [{"description": "Item", "quantity": 0, "unit_price": 10}]},
        {"client_name": "Valid", "items": [{"description": "Item", "quantity": 1, "unit_price": 0}]},
        {"client_name": "Valid", "items": [{"description": "Item", "quantity": 1, "unit_price": -5}]},
    ],
)
def test_invalid_payloads_return_422(client, payload):
    resp = client.post("/invoices", json=payload)
    assert resp.status_code == 422


def test_pdf_endpoint_streams_valid_pdf_document(client):
    created = client.post(
        "/invoices",
        json={
            "client_name": "Davidorlah Ltd",
            "items": [{"description": "Backend Audit", "quantity": 2, "unit_price": 250.0}],
        },
    )
    inv_id = created.json()["id"]

    pdf_resp = client.get(f"/invoices/{inv_id}/pdf")
    assert pdf_resp.status_code == 200
    assert pdf_resp.headers["content-type"].startswith("application/pdf")
    assert pdf_resp.content.startswith(b"%PDF-")
    assert len(pdf_resp.content) > 500


def test_sqlite_enforces_foreign_key_and_check_constraints(client):
    conn = sqlite3.connect(database.DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute(
                "INSERT INTO line_items (invoice_id, description, quantity, unit_price) VALUES (999, 'Orphan', 1, 10.0)"
            )
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute("INSERT INTO invoices (client_name, status) VALUES ('Bad', 'pending')")
    finally:
        conn.close()

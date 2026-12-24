from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)


@patch("api.routes.registry")
def test_health_endpoint_returns_ok(mock_registry):
    mock_registry.count.return_value = 0
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


@pytest.mark.parametrize("body", [
    {"question": ""},
    {"question": "   "},
    {"question": "x" * 501},
    {"question": "ok", "top_k": 0},
    {"question": "ok", "top_k": 500},
    {},
])
def test_bad_questions_are_refused(body):
    assert client.post("/query", json=body).status_code == 422


@patch("api.routes.run_query")
def test_answer_comes_with_its_passages(mock_query):
    mock_query.return_value = {
        "answer": "14 days", "sources": ["a.pdf"], "latency_ms": 10, "chunks_used": 1,
        "excerpts": [{"source": "a.pdf", "text": "Payable within 14 days"}],
    }
    body = client.post("/query", json={"question": "When?"}).json()
    assert body["answer"] == "14 days"
    assert body["excerpts"][0]["text"] == "Payable within 14 days"


@patch("api.routes.run_query", side_effect=ConnectionError)
def test_clear_message_when_ollama_is_off(mock_query):
    response = client.post("/query", json={"question": "When?"})
    assert response.status_code == 503
    assert "Ollama" in response.json()["detail"]


@patch("api.routes.registry")
def test_documents_endpoint_returns_list(mock_registry):
    mock_registry.get_all.return_value = [
        {"filename": "test.pdf", "chunk_count": 5, "status": "ok"}
    ]
    response = client.get("/documents")
    assert response.status_code == 200
    data = response.json()
    assert "documents" in data
    assert "total" in data
    assert isinstance(data["documents"], list)


@pytest.fixture
def folder(tmp_path, monkeypatch):
    docs = tmp_path / "docs"
    docs.mkdir()
    monkeypatch.setattr("api.routes.DOCS_PATH", docs)
    return docs


@pytest.mark.parametrize("path", ["../secret.txt", "/etc/passwd", "a/../../secret.txt"])
def test_only_files_in_the_document_folder(folder, path):
    assert client.post("/ingest", json={"file_path": path}).status_code == 400


@patch("api.routes.ingest_file", return_value={"status": "ok", "doc_name": "x.txt", "chunks_created": 1})
def test_upload_cannot_leave_the_folder(mock_ingest, folder):
    response = client.post("/upload", files={"file": ("../../x.txt", b"hello")})
    assert response.status_code == 200
    assert [p.name for p in folder.iterdir()] == ["x.txt"]
    assert not (folder.parent.parent / "x.txt").exists()


def test_upload_does_not_overwrite(folder):
    (folder / "x.txt").write_text("first")
    assert client.post("/upload", files={"file": ("x.txt", b"second")}).status_code == 409
    assert (folder / "x.txt").read_text() == "first"


def test_upload_limits_type_and_size(folder, monkeypatch):
    assert client.post("/upload", files={"file": ("x.exe", b"x")}).status_code == 400
    monkeypatch.setenv("MAX_FILE_SIZE_MB", "1")
    assert client.post("/upload", files={"file": ("x.txt", b"x" * 1_100_000)}).status_code == 413
    assert list(folder.iterdir()) == []


def test_damaged_pdf_is_explained_and_not_kept(folder):
    response = client.post("/upload", files={"file": ("x.pdf", b"this is no pdf")})
    assert response.status_code == 422
    assert list(folder.iterdir()) == []


def test_page_and_its_files_are_served():
    assert "Sovereign Document Agent" in client.get("/").text
    for name in ("app.js", "style.css", "archivo.woff2"):
        assert client.get(f"/static/{name}").status_code == 200

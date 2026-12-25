from types import SimpleNamespace
from unittest.mock import patch

from src.ingestor import chunk_text, ingest_file


def test_chunk_text_returns_list():
    text = "Hello world. " * 100
    chunks = chunk_text(text)
    assert isinstance(chunks, list)
    assert all(isinstance(c, str) for c in chunks)


def test_chunk_text_respects_size():
    text = "Word " * 500
    chunks = chunk_text(text)
    max_allowed = 500 + 100
    for chunk in chunks:
        assert len(chunk) <= max_allowed


@patch("src.ingestor.registry")
def test_ingest_file_skips_if_already_indexed(mock_registry):
    mock_registry.is_indexed.return_value = True
    result = ingest_file("some_file.pdf")
    assert result["status"] == "skipped"
    assert result["chunks_created"] == 0


def test_nothing_of_a_replaced_file_stays(tmp_path, monkeypatch):
    stored = {"a.txt_0": "old", "a.txt_1": "old", "a.txt_2": "old"}
    database = SimpleNamespace(
        get=lambda where: {"ids": list(stored)},
        add_texts=lambda texts, metadatas, ids: stored.update(zip(ids, texts)),
        delete=lambda ids: [stored.pop(i) for i in ids],
    )
    monkeypatch.setattr("src.ingestor.get_vectorstore", lambda: database)
    monkeypatch.setenv("REGISTRY_PATH", str(tmp_path / "registry.json"))
    (tmp_path / "a.txt").write_text("Only one short passage is left.", encoding="utf-8")
    assert ingest_file(str(tmp_path / "a.txt"), force=True)["chunks_created"] == 1
    assert stored == {"a.txt_0": "Only one short passage is left."}


@patch("src.pipeline.search", return_value=([], []))
def test_nothing_found_never_asks_the_model(mock_search):
    from src.generator import NOT_FOUND
    from src.pipeline import run_query
    result = run_query("Anything?")
    assert (result["answer"], result["status"], result["evidence"]) == (NOT_FOUND, "not_found", None)

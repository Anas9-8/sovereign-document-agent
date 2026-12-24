from unittest.mock import patch

from src.ingestor import chunk_text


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
    from src.ingestor import ingest_file
    result = ingest_file("some_file.pdf")
    assert result["status"] == "skipped"
    assert result["chunks_created"] == 0


@patch("src.pipeline.get_relevant_chunks")
def test_nothing_found_never_asks_the_model(mock_chunks):
    mock_chunks.return_value = []
    from src.generator import NOT_FOUND
    from src.pipeline import run_query
    result = run_query("Anything?")
    assert result["answer"] == NOT_FOUND
    assert result["sources"] == []


@patch("src.pipeline.generate_answer", return_value={"answer": "ok", "latency_ms": 1})
@patch("src.pipeline.get_relevant_chunks")
def test_every_source_is_named_once(mock_chunks, mock_answer):
    mock_chunks.return_value = [{"source": n, "text": "x"} for n in ("b.pdf", "a.pdf", "b.pdf")]
    from src.pipeline import run_query
    assert run_query("Anything?")["sources"] == ["b.pdf", "a.pdf"]

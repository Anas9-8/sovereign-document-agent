"""Exact source, valid version, and the check of every number. None of this needs Ollama."""
from datetime import date
from types import SimpleNamespace

import pytest

from scripts.create_mock_docs import SOPS, write
from src import registry
from src.checker import best_passage, unsupported_numbers
from src.ingestor import load_document, make_passages, read_header
from src.pipeline import judge
from src.retriever import search

TODAY = date(2026, 12, 24)


@pytest.fixture(scope="module")
def files(tmp_path_factory):
    folder = tmp_path_factory.mktemp("sops")
    return {(sop[0], sop[1]): load_document(str(write(*sop, folder))) for sop in SOPS}


@pytest.fixture
def documents(files, tmp_path, monkeypatch):
    monkeypatch.setenv("REGISTRY_PATH", str(tmp_path / "registry.json"))
    for (doc_id, version), pages in files.items():
        registry.add_entry(f"{doc_id}_v{version}.pdf", 1, read_header(pages[0][1]))


def fake_store(monkeypatch, *found):
    results = [(SimpleNamespace(page_content=text, metadata=meta), 0.5) for text, meta in found]
    store = SimpleNamespace(similarity_search_with_relevance_scores=lambda question, k: results[:k])
    monkeypatch.setattr("src.retriever.get_vectorstore", lambda: store)


def test_header_is_read_from_the_pdf(files):
    assert read_header(files[("SOP-012", 2)][0][1]) == {"doc_id": "SOP-012", "version": 2, "valid_from": "01.10.2026"}
    assert read_header("Just a letter") == {"doc_id": None, "version": None, "valid_from": None}


def test_every_passage_knows_page_and_section(files):
    passages = make_passages(files[("SOP-012", 2)])
    assert [(p["page"], p["section"]) for p in passages] == [
        (1, "1 Zweck"), (1, "2 Beladen"), (1, "3 Start"), (2, "4 Röhrchen gebrochen"), (2, "5 Reinigung")]
    assert "30 Minuten warten" in passages[3]["text"]
    assert all(p["text"].startswith("Arbeiten mit der Zentrifuge") for p in passages)


def test_text_without_headings_still_works():
    assert make_passages([(None, "Only one line")]) == [{"text": "Only one line", "page": None, "section": None}]


def test_newest_started_version_is_valid(documents):
    assert registry.valid_versions(TODAY)["SOP-012"] == 2
    # one day before version 2 starts, version 1 still counts
    assert registry.valid_versions(date(2026, 9, 30))["SOP-012"] == 1
    states = {(d["doc_id"], d["version"]): d["state"] for d in registry.get_all(TODAY)}
    assert states[("SOP-012", 1)] == "replaced" and states[("SOP-012", 2)] == "valid"
    assert {d["state"] for d in registry.get_all(date(2026, 9, 30)) if d["version"] == 2 and d["doc_id"] == "SOP-012"} == {"future"}


def test_old_version_is_held_back_and_named(documents, monkeypatch):
    fake_store(monkeypatch,
               ("10 Minuten warten", {"source": "a", "doc_id": "SOP-012", "version": 1}),
               ("30 Minuten warten", {"source": "b", "doc_id": "SOP-012", "version": 2, "page": 2}),
               ("A letter", {"source": "letter.txt"}))
    passages, held_back = search("Wie lange warten?", top_k=3, today=TODAY)
    assert [p["text"] for p in passages] == ["30 Minuten warten", "A letter"]
    assert held_back == [{"doc_id": "SOP-012", "version": 1, "valid_version": 2}]


def test_a_rare_word_of_the_question_lifts_the_right_passage(documents, monkeypatch):
    meta = {"doc_id": "SOP-021", "version": 3}
    fake_store(monkeypatch, *[(text, meta) for text in (
        "2 Tägliche Kontrolle\nVor der ersten Benutzung prüfen.", "5 Defekte Pipetten\nMit rotem Aufkleber sperren.",
        "1 Zweck\nFür alle Kolbenhubpipetten.", "3 Dichtheit\nGrößtes Volumen aufnehmen und 20 Sekunden senkrecht halten.")])
    passages, _ = search("Wie prüfe ich, ob eine Pipette dicht ist?", top_k=3, today=TODAY)
    assert "3 Dichtheit" in [p["text"].split("\n")[0] for p in passages]  # by meaning alone it was only number four


def test_reading_a_file_again_replaces_its_entry(documents):
    before = registry.count()
    registry.add_entry("SOP-007_v2.pdf", 7)
    assert registry.count() == before


@pytest.mark.parametrize("answer, wrong", [
    ("Warten Sie 30 Minuten.", []),
    ("Warten Sie dreißig Minuten.", []),
    ("Warten Sie 10 Minuten.", ["10"]),
    ("Höchstens 0.1 g.", []),
])
def test_numbers_must_be_in_the_passages(answer, wrong):
    assert unsupported_numbers(answer, [{"text": "30 Minuten warten"}, {"text": "höchstens 0,1 g"}]) == wrong


def test_best_passage_is_the_one_that_proves_the_answer():
    passages = [{"text": "Rotor reinigen"}, {"text": "30 Minuten warten, dann öffnen"}]
    assert best_passage("Sie müssen 30 Minuten warten.", passages) == 1
    assert best_passage("xyz", passages) is None


def test_an_invented_number_becomes_a_warning():
    passages = [{"text": "30 Minuten warten"}]
    assert judge("Sie müssen 30 Minuten warten.", passages, [])["status"] == "found"
    result = judge("Sie müssen 45 Minuten warten.", passages, [])
    assert (result["status"], result["unsupported_numbers"]) == ("check", ["45"])
    assert judge("Dazu steht nichts in den Dokumenten.", passages, [])["evidence"] is None

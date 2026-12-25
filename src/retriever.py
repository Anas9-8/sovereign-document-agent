"""Finds the passages that fit a question. Passages from versions that are not valid are held back."""
import os
import re

from src import registry
from src.logger import get_logger
from src.vectorstore import get_vectorstore

logger = get_logger(__name__)


def rare_words_first(question, results):
    """Sorts the matches again: a word of the question that only few passages contain counts more.

    Search by meaning alone can miss the passage "Dichtheit" for the question "Ist die Pipette dicht?".
    """
    words = {w[:5] for w in re.findall(r"\w{4,}", question.lower())}  # the first five letters: prüfe, prüfen, Prüfung
    texts = [doc.page_content.lower() for doc, _ in results]
    found = {w: sum(w in text for text in texts) for w in words}
    bonus = [sum(1 / found[w] for w in words if w in text) for text in texts]
    order = sorted(range(len(results)), key=lambda i: results[i][1] + 0.2 * bonus[i], reverse=True)
    return [results[i] for i in order]


def search(question, top_k=None, today=None):
    """Returns (passages, held_back).

    held_back names documents that would have been among the best matches but are not valid
    today, so the page can warn people who still have the old file.
    """
    top_k = top_k or int(os.getenv("TOP_K_RESULTS", "3"))
    # ask for more, because some matches may belong to an old version
    results = rare_words_first(question, get_vectorstore().similarity_search_with_relevance_scores(question, k=top_k * 4))
    valid = registry.valid_versions(today)

    passages, held_back = [], {}
    for position, (doc, score) in enumerate(results):
        meta = doc.metadata
        doc_id, version = meta.get("doc_id"), meta.get("version")
        if doc_id and version and version != valid.get(doc_id):
            if position < top_k:
                held_back[(doc_id, version)] = {"doc_id": doc_id, "version": version, "valid_version": valid.get(doc_id)}
            continue
        if len(passages) < top_k:
            passages.append({
                "text": doc.page_content,
                "score": round(score, 4),
                **{k: meta.get(k) for k in ("source", "doc_id", "version", "valid_from", "page", "section")},
            })
    # the question itself is not logged, it may contain personal data
    logger.info("Found %d passages, held back %d old versions", len(passages), len(held_back))
    return passages, list(held_back.values())

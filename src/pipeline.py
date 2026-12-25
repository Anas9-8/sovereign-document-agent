import time

from src.checker import best_passage, unsupported_numbers
from src.generator import NOT_FOUND, generate_answer
from src.logger import get_logger
from src.retriever import search

logger = get_logger(__name__)

FOUND, NOTHING, CHECK = "found", "not_found", "check"


def judge(answer, passages, held_back):
    """Adds the exact source and the warnings to an answer."""
    nothing = not passages or NOT_FOUND.rstrip(".").lower() in answer.lower()
    wrong = [] if nothing else unsupported_numbers(answer, passages)
    evidence = None if nothing else best_passage(answer, passages)
    status = NOTHING if nothing else CHECK if wrong or evidence is None else FOUND
    return {
        "answer": NOT_FOUND if nothing else answer,
        "status": status,
        "evidence": evidence,
        "unsupported_numbers": wrong,
        "held_back": held_back,
        "excerpts": passages,
    }


def run_query(question, top_k=None):
    """Search, let the local model answer, check the answer, and return everything a person needs to verify it."""
    start = time.time()
    passages, held_back = search(question, top_k=top_k)
    answer = generate_answer(question, passages)["answer"]
    result = judge(answer, passages, held_back)
    result["latency_ms"] = int((time.time() - start) * 1000)
    logger.info("Question answered in %d ms, status %s", result["latency_ms"], result["status"])
    return result

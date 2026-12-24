import os
import time

from src.generator import generate_answer
from src.logger import get_logger
from src.retriever import get_relevant_chunks

logger = get_logger(__name__)


def run_query(question, top_k=None):
    """Find the best excerpts, let the local model answer, and return both so a person can compare them."""
    if top_k is None:
        top_k = int(os.getenv("TOP_K_RESULTS", "3"))

    start = time.time()
    chunks = get_relevant_chunks(question, top_k=top_k)
    result = generate_answer(question, chunks)
    total_ms = int((time.time() - start) * 1000)

    logger.info("Question answered in %d ms", total_ms)
    return {
        "answer": result["answer"],
        # best match first, every file once
        "sources": list(dict.fromkeys(chunk["source"] for chunk in chunks)),
        "excerpts": chunks,
        "latency_ms": total_ms,
        "chunks_used": len(chunks),
    }

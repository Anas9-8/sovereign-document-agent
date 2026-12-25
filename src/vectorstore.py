import os
import threading

from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings

from src.logger import get_logger

logger = get_logger(__name__)

_vectorstore_instance = None
_vectorstore_lock = threading.Lock()


def get_vectorstore():
    """The database of all passages. It is opened once and shared by all requests."""
    global _vectorstore_instance
    if _vectorstore_instance is None:
        with _vectorstore_lock:
            if _vectorstore_instance is None:
                embeddings = OllamaEmbeddings(
                    # A model made for comparing sentences, also in German. The chat model is bad at this.
                    model=os.getenv("OLLAMA_EMBED_MODEL", "paraphrase-multilingual"),
                    base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
                )
                _vectorstore_instance = Chroma(
                    collection_name="documents",
                    persist_directory=os.getenv("CHROMA_PATH", "./data/chroma"),
                    embedding_function=embeddings,
                )
                logger.info("Initialized ChromaDB vectorstore")
    return _vectorstore_instance

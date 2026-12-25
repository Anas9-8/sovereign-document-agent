"""Reads files and cuts them into passages. Every passage remembers exactly where it comes from."""
import os
import re
import time
from pathlib import Path

from docx import Document as DocxDocument
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader

from src import registry
from src.logger import get_logger
from src.validator import validate_file
from src.vectorstore import get_vectorstore

logger = get_logger(__name__)

SUPPORTED_EXT = {".pdf", ".txt", ".docx", ".csv"}
HEADER = {
    "doc_id": re.compile(r"Dokument:\s*(\S+)"),
    "version": re.compile(r"Version:\s*(\d+)"),
    "valid_from": re.compile(r"G(?:ü|ue)ltig ab:\s*(\d{2}\.\d{2}\.\d{4})"),
}
# a numbered heading on its own line, such as "4 Röhrchen gebrochen"
HEADING = re.compile(r"(?m)^(\d+(?:\.\d+)*\.? [A-ZÄÖÜ][^\n]{0,60})$")


def load_document(file_path):
    """Returns a list of (page number, text). Only PDF files have real pages."""
    path = Path(file_path)
    ext = path.suffix.lower()
    if ext == ".pdf":
        pages = [(i, page.extract_text() or "") for i, page in enumerate(PdfReader(file_path).pages, 1)]
    elif ext == ".docx":
        pages = [(None, "\n".join(p.text for p in DocxDocument(file_path).paragraphs))]
    elif ext in (".txt", ".csv"):
        pages = [(None, path.read_text(encoding="utf-8"))]
    else:
        raise ValueError(f"Unsupported file type: {ext}")
    logger.info("Loaded: %s (%d pages)", path.name, len(pages))
    return pages


def read_header(text):
    """Document number, version and date from the first page. Files without a header get None."""
    found = {name: pattern.search(text) for name, pattern in HEADER.items()}
    header = {name: match.group(1) if match else None for name, match in found.items()}
    header["version"] = int(header["version"]) if header["version"] else None
    return header


def split_sections(text):
    """Cuts a page at its numbered headings: [(heading or None, text)]."""
    parts = HEADING.split(text)
    sections = [(None, parts[0])] if parts[0].strip() else []
    return sections + [(parts[i].strip(), parts[i + 1]) for i in range(1, len(parts), 2)]


def chunk_text(text):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=int(os.getenv("CHUNK_SIZE", "500")),
        chunk_overlap=int(os.getenv("CHUNK_OVERLAP", "50")),
    )
    return splitter.split_text(text)


def make_passages(pages):
    """All passages of one document with page and section."""
    passages = []
    for page, text in pages:
        sections = split_sections(text)
        # the lines above the first heading hold the title, it tells the search what a section is about
        title = ""
        if len(sections) > 1 and sections[0][0] is None:
            title = sections[0][1].strip().split("\n")[-1].strip()
            sections = sections[1:]
        for heading, body in sections:
            for chunk in chunk_text(body):
                text = "\n".join(line for line in (title, heading, chunk) if line)
                passages.append({"text": text, "page": page, "section": heading})
    return passages


def _store(passages, source, header):
    metadatas = [
        # the database cannot store None, so unknown fields are left out
        {k: v for k, v in {"source": source, "page": p["page"], "section": p["section"], **header}.items() if v is not None}
        for p in passages
    ]
    database, ids = get_vectorstore(), [f"{source}_{i}" for i in range(len(passages))]
    before = database.get(where={"source": source})["ids"]
    database.add_texts(texts=[p["text"] for p in passages], metadatas=metadatas, ids=ids)  # replaces passages with the same id
    # a new file with the same name may be shorter, so nothing of the old one may stay
    if left := sorted(set(before) - set(ids)):
        database.delete(ids=left)


def ingest_file(file_path, force=False):
    path = Path(file_path)
    if not force and registry.is_indexed(path.name):
        logger.info("Skipped (already indexed): %s", path.name)
        return {"doc_name": path.name, "chunks_created": 0, "status": "skipped"}

    valid, reason = validate_file(file_path)
    if not valid:
        logger.warning("Invalid file: %s: %s", path.name, reason)
        return {"doc_name": path.name, "chunks_created": 0, "status": f"invalid: {reason}"}

    start = time.time()
    pages = load_document(file_path)
    passages = make_passages(pages)
    if not passages:
        return {"doc_name": path.name, "chunks_created": 0, "status": "invalid: no text found, maybe a scan"}
    header = read_header(pages[0][1])
    _store(passages, path.name, header)
    registry.add_entry(path.name, len(passages), header)
    logger.info("Ingested: %s, %d passages in %d ms", path.name, len(passages), (time.time() - start) * 1000)
    return {"doc_name": path.name, "chunks_created": len(passages), "status": "ok"}


def ingest_folder(folder_path=None):
    folder = Path(folder_path or os.getenv("DOCS_PATH", "./data/docs"))
    files = [f for f in folder.iterdir() if f.is_file() and f.suffix.lower() in SUPPORTED_EXT]
    logger.info("Found %d supported files in %s", len(files), folder)
    return [ingest_file(str(f)) for f in sorted(files)]

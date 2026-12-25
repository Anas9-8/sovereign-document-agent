"""The list of all documents, and which version of each document is valid today."""
import json
import os
from datetime import date, datetime, timezone
from pathlib import Path

from src.logger import get_logger

logger = get_logger(__name__)


def _registry_path():
    return Path(os.getenv("REGISTRY_PATH", "./data/registry.json"))


def _load():
    path = _registry_path()
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else []


def _save(entries):
    path = _registry_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(entries, indent=2, ensure_ascii=False), encoding="utf-8")


def is_indexed(filename):
    return any(e["filename"] == filename for e in _load())


def add_entry(filename, chunk_count, header=None):
    header = header or {"doc_id": None, "version": None, "valid_from": None}
    # a file that is read again replaces its old entry
    entries = [e for e in _load() if e["filename"] != filename]
    entries.append({
        "filename": filename,
        "ingested_at": datetime.now(timezone.utc).isoformat(),
        "chunk_count": chunk_count,
        "status": "ok",
        **header,
    })
    _save(entries)
    logger.info("Registered: %s (%d passages)", filename, chunk_count)


def _started(entry, today):
    if not entry.get("valid_from"):
        return True
    return datetime.strptime(entry["valid_from"], "%d.%m.%Y").date() <= today


def valid_versions(today=None):
    """{document number: valid version}. A version that starts in the future does not count yet."""
    today = today or date.today()
    valid = {}
    for e in _load():
        if e.get("doc_id") and e.get("version") and _started(e, today):
            valid[e["doc_id"]] = max(e["version"], valid.get(e["doc_id"], 0))
    return valid


def get_all(today=None):
    """All documents. "state" says whether staff may still work with this file."""
    today = today or date.today()
    valid = valid_versions(today)
    rows = []
    for e in _load():
        state = "valid"
        if e.get("doc_id") and e.get("version"):
            if not _started(e, today):
                state = "future"
            elif e["version"] < valid[e["doc_id"]]:
                state = "replaced"
        rows.append({**e, "state": state})
    return rows


def count():
    return len(_load())

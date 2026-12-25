import os
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, Query, Request, UploadFile
from pydantic import BaseModel, Field

from src.ingestor import SUPPORTED_EXT, ingest_file
from src.pipeline import run_query
from src import registry

router = APIRouter()

DOCS_PATH = Path(os.getenv("DOCS_PATH", "./data/docs"))


class QueryRequest(BaseModel):
    question: str = Field(min_length=1, max_length=500, pattern=r"\S")
    top_k: int = Field(default=3, ge=1, le=10)


class QueryResponse(BaseModel):
    answer: str
    status: str  # found, not_found or check
    evidence: int | None = None  # position of the passage that proves the answer
    unsupported_numbers: list[str] = []
    held_back: list[dict] = []  # old versions that also matched
    excerpts: list[dict] = []
    latency_ms: int


class DocumentsResponse(BaseModel):
    documents: list[dict]
    total: int


class HealthResponse(BaseModel):
    status: str
    indexed_docs: int
    model: str


class UploadResponse(BaseModel):
    filename: str
    passages: int


def own_page_only(request: Request):
    """A foreign web page in the same browser must not be able to put files into this program."""
    if request.headers.get("sec-fetch-site", "same-origin") not in ("same-origin", "none"):
        raise HTTPException(status_code=403, detail="Files can only be added on the page of this program")


@router.post("/query", response_model=QueryResponse)
def query_documents(req: QueryRequest):
    return run_query(req.question, top_k=req.top_k)


@router.get("/documents", response_model=DocumentsResponse)
def list_documents():
    docs = registry.get_all()
    return {"documents": docs, "total": len(docs)}


@router.get("/health", response_model=HealthResponse)
def health_check():
    return {
        "status": "ok",
        "indexed_docs": registry.count(),
        "model": os.getenv("OLLAMA_MODEL", "qwen2.5:3b"),
    }


@router.post("/upload", response_model=UploadResponse, dependencies=[Depends(own_page_only)])
def upload_document(file: UploadFile = File(...), force: bool = Query(False, description="Replace a file with the same name")):
    # Keep only the last part of the name, so "../../x.txt" cannot leave the document folder
    filename = Path((file.filename or "").replace("\\", "/")).name
    if not filename or filename.startswith("."):
        raise HTTPException(status_code=400, detail="No valid filename provided")
    if Path(filename).suffix.lower() not in SUPPORTED_EXT:
        raise HTTPException(status_code=400, detail=f"Supported file types: {', '.join(sorted(SUPPORTED_EXT))}")

    DOCS_PATH.mkdir(parents=True, exist_ok=True)
    path = DOCS_PATH / filename
    if path.exists() and not force:
        raise HTTPException(status_code=409, detail="A file with this name already exists. Use force=true to replace it.")
    limit = int(os.getenv("MAX_FILE_SIZE_MB", "50")) * 1024 * 1024
    content = file.file.read(limit + 1)
    if len(content) > limit:
        raise HTTPException(status_code=413, detail="File is too large")

    before = path.read_bytes() if path.exists() else None
    path.write_bytes(content)
    try:
        result = ingest_file(str(path), force=True)
        if result["status"] != "ok":
            raise HTTPException(status_code=422, detail=result["status"])
    except Exception as problem:
        # whatever went wrong: the folder looks the same as before
        if before is None:
            path.unlink(missing_ok=True)
        else:
            path.write_bytes(before)
        if isinstance(problem, (HTTPException, ConnectionError)):
            raise
        raise HTTPException(status_code=422, detail="The file could not be read. Is it damaged?") from problem
    return {"filename": filename, "passages": result["chunks_created"]}

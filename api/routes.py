import os
from pathlib import Path

from fastapi import APIRouter, UploadFile, File, HTTPException, Query
from pydantic import BaseModel, Field

from src.ingestor import ingest_file
from src.pipeline import run_query
from src import registry

router = APIRouter()

DOCS_PATH = Path(os.getenv("DOCS_PATH", "./data/docs"))


class IngestRequest(BaseModel):
    file_path: str


class IngestResponse(BaseModel):
    status: str
    doc_name: str
    chunks_created: int


class QueryRequest(BaseModel):
    question: str = Field(min_length=1, max_length=500, pattern=r"\S")
    top_k: int = Field(default=3, ge=1, le=10)


class QueryResponse(BaseModel):
    answer: str
    sources: list[str]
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
    status: str
    filename: str
    chunks_created: int
    message: str | None = None


@router.post("/ingest", response_model=IngestResponse)
def ingest_document(req: IngestRequest):
    # Only files inside the document folder, otherwise a caller could read any file on this computer
    path = (DOCS_PATH / req.file_path).resolve()
    if not path.is_relative_to(DOCS_PATH.resolve()):
        raise HTTPException(status_code=400, detail="Only files inside the document folder are allowed")
    return ingest_file(str(path))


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


@router.post("/upload", response_model=UploadResponse)
def upload_document(
    file: UploadFile = File(...),
    force: bool = Query(False, description="Force re-ingest even if already indexed"),
):
    # Keep only the last part of the name, so "../../x.txt" cannot leave the document folder
    filename = Path((file.filename or "").replace("\\", "/")).name
    if not filename or filename.startswith("."):
        raise HTTPException(status_code=400, detail="No valid filename provided")

    ext = Path(filename).suffix.lower()
    if ext not in {".pdf", ".docx", ".txt", ".csv"}:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: {ext}. Supported: .pdf, .docx, .txt, .csv",
        )

    DOCS_PATH.mkdir(parents=True, exist_ok=True)

    file_path = DOCS_PATH / filename
    if file_path.exists() and not force:
        raise HTTPException(status_code=409, detail="A file with this name already exists. Use force=true to replace it.")

    limit = int(os.getenv("MAX_FILE_SIZE_MB", "50")) * 1024 * 1024
    content = file.file.read(limit + 1)
    if len(content) > limit:
        raise HTTPException(status_code=413, detail="File is too large")
    file_path.write_bytes(content)

    try:
        result = ingest_file(str(file_path), force=force)
    except ConnectionError:
        file_path.unlink(missing_ok=True)
        raise
    except Exception as exc:
        # Damaged PDFs and wrongly named files end up here
        file_path.unlink(missing_ok=True)
        raise HTTPException(status_code=422, detail="The file could not be read. Is it damaged?") from exc

    if result["status"] == "skipped":
        return {
            "status": "skipped",
            "filename": filename,
            "chunks_created": 0,
            "message": "File already indexed. Use force=true to re-ingest.",
        }

    if result["status"].startswith("invalid"):
        file_path.unlink(missing_ok=True)
        raise HTTPException(status_code=400, detail=result["status"])

    if result["status"] == "ok":
        return {
            "status": "success",
            "filename": filename,
            "chunks_created": result["chunks_created"],
            "message": f"Successfully ingested {result['chunks_created']} chunks",
        }

    return {
        "status": result["status"],
        "filename": filename,
        "chunks_created": result["chunks_created"],
        "message": None,
    }

from pathlib import Path
import os

import httpx
from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from starlette.concurrency import run_in_threadpool

from app.services.touhemi_documents import DocumentStore, MAX_BYTES

ROOT = Path(__file__).resolve().parents[4]
store = DocumentStore(Path(os.environ.get("TOUHEMI_DATA_DIR", ROOT / "data" / "touhemi" / "store")))
router = APIRouter()


@router.get("/health")
def health(): return {"status": "ok", "milestone": "document-import"}


@router.get("/models")
async def models():
    try:
        async with httpx.AsyncClient(timeout=2, trust_env=False) as client:
            response = await client.get("http://127.0.0.1:11434/api/tags")
            response.raise_for_status()
            names = [model["name"] for model in response.json().get("models", [])]
        return {"ollama": True, "installed": names, "required": ["qwen3:4b", "bge-m3:latest"]}
    except Exception:
        return {"ollama": False, "installed": [], "required": ["qwen3:4b", "bge-m3:latest"]}


@router.get("/documents")
def documents(): return store.list()


@router.post("/documents")
async def upload(file: UploadFile = File(...)):
    try:
        content = await file.read(MAX_BYTES + 1)
        document, duplicate = await run_in_threadpool(store.ingest, file.filename or "file", content)
        return {"document": document, "duplicate": duplicate}
    except ValueError as error:
        code = str(error)
        if code not in {"file_too_large", "empty_file", "unsupported_format", "encrypted_pdf", "too_many_pages", "too_many_rows", "too_much_text", "archive_too_large"}: code = "invalid_file"
        raise HTTPException(413 if code == "file_too_large" else 400, detail=code) from None
    except Exception:
        raise HTTPException(400, detail="invalid_file") from None
    finally:
        await file.close()


@router.get("/documents/{document_id}")
def document(document_id: str):
    result = store.get(document_id)
    if not result: raise HTTPException(404, "document_not_found")
    return result


@router.get("/documents/{document_id}/original")
def original(document_id: str):
    result = store.get(document_id)
    if not result: raise HTTPException(404, "document_not_found")
    path = store.root / "originals" / (result["id"] + result["extension"])
    return FileResponse(path, filename=result["filename"])


@router.get("/search")
def search(q: str = ""):
    if not 2 <= len(q.strip()) <= 150: raise HTTPException(400, "query_length")
    return {"mode": "keyword", "results": store.search(q.strip())}

"""FastAPI service for AI-powered OCR document analysis."""

from __future__ import annotations

import logging
import shutil
import tempfile
import time
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import JSONResponse

from core import MAX_UPLOAD_BYTES, analyze_local_document, preprocess_image, validate_upload
from schemas import DocumentAnalysis, HealthResponse

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Keep docs usable even when the provider key has not yet been configured."""
    yield


app = FastAPI(
    title="AI-Powered OCR Document Analysis and Text Extraction System",
    description="Offline local OCR with Tesseract and a Tobacco-3482 ResNet classifier.",
    version="3.0.0",
    lifespan=lifespan,
)


async def save_upload(upload: UploadFile, destination: Path) -> Path:
    """Stream an upload to disk while enforcing the configured size limit."""
    target = destination / (Path(upload.filename or "upload").name)
    total = 0
    with target.open("wb") as output:
        while chunk := await upload.read(1024 * 1024):
            total += len(chunk)
            if total > MAX_UPLOAD_BYTES:
                output.close()
                target.unlink(missing_ok=True)
                raise HTTPException(413, f"File exceeds the {MAX_UPLOAD_BYTES // 1024 // 1024} MB upload limit.")
            output.write(chunk)
    await upload.seek(0)
    return target


@app.post("/api/v1/analyze", response_model=DocumentAnalysis, summary="Analyze a PDF or image")
async def analyze_document(file: UploadFile = File(...)) -> DocumentAnalysis:
    """Run validation → preprocessing → ResNet classification → Tesseract OCR → local analysis."""
    validate_upload(file.filename, file.content_type)
    started = time.perf_counter()
    work_dir = Path(tempfile.mkdtemp(prefix="ocr-analysis-"))
    try:
        source = await save_upload(file, work_dir)
        processed, preprocessing = preprocess_image(source, work_dir)
        return analyze_local_document(source.name, processed, preprocessing, round((time.perf_counter() - started) * 1000, 2))
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Document analysis failed")
        raise HTTPException(500, f"Local OCR analysis failed: {exc}") from exc
    finally:
        shutil.rmtree(work_dir, ignore_errors=True)


@app.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """Return service state without revealing secret configuration."""
    return HealthResponse(status="healthy", service="ocr-document-analysis")


@app.exception_handler(HTTPException)
async def http_exception_handler(_, exc: HTTPException) -> JSONResponse:
    """Keep expected errors in a stable JSON envelope."""
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})

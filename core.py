"""Local, offline document-analysis pipeline used by the API."""
from __future__ import annotations
from pathlib import Path
from fastapi import HTTPException
from local_pipeline import DocumentClassifier, analyze_text, ocr_image, preprocess_image as _preprocess
from schemas import DocumentAnalysis, OCRPage, PreprocessingInfo

ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg"}
MAX_UPLOAD_BYTES = 20 * 1024 * 1024
_classifier: DocumentClassifier | None = None

def validate_upload(filename: str | None, content_type: str | None) -> None:
    suffix = Path(filename or "").suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(415, "Supported local formats: PNG, JPG, JPEG.")
    if content_type and not content_type.startswith("image/"):
        raise HTTPException(415, "File content type does not match its extension.")

def preprocess_image(source: Path, work_dir: Path) -> tuple[Path, PreprocessingInfo]:
    try:
        output, operations = _preprocess(source, work_dir)
        return output, PreprocessingInfo(applied=True, operations=operations)
    except Exception as exc:
        raise HTTPException(422, f"Unable to read image: {exc}") from exc

def get_classifier() -> DocumentClassifier:
    global _classifier
    if _classifier is None: _classifier = DocumentClassifier()
    return _classifier

def analyze_local_document(source_name: str, processed: Path, preprocessing: PreprocessingInfo, processing_ms: float) -> DocumentAnalysis:
    try:
        prediction = get_classifier().predict(processed)
        text, ocr_confidence = ocr_image(processed)
    except RuntimeError as exc:
        raise HTTPException(503, str(exc)) from exc
    analysis = analyze_text(text, prediction, ocr_confidence)
    return DocumentAnalysis(source_file=source_name, preprocessing=preprocessing, pages=[OCRPage(page_number=1, markdown=text, text=text)], analysis=analysis, processing_ms=processing_ms)

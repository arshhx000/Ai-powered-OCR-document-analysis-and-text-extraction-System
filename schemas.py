"""Typed public contracts for the OCR analysis API."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class PreprocessingInfo(BaseModel):
    """Operations applied before OCR; PDFs are sent unchanged."""
    applied: bool
    operations: list[str] = Field(default_factory=list)


class OCRPage(BaseModel):
    """Recognized content for one physical page/image."""
    page_number: int = Field(ge=1)
    markdown: str
    text: str


class DocumentFields(BaseModel):
    """AI-extracted fields. JSON values support varied document layouts."""
    document_type: Literal[
        "advertisement", "email", "form", "letter", "memo", "news", "note",
        "report", "resume", "scientific", "unknown_needs_review",
    ]
    summary: str
    classification_confidence: float = Field(ge=0, le=1)
    ocr_confidence: float = Field(ge=0, le=1)
    needs_review: bool
    review_reason: str | None = None
    key_fields: dict[str, Any] = Field(default_factory=dict)
    tables: list[list[dict[str, Any]]] = Field(default_factory=list)
    top_predictions: list[dict[str, Any]] = Field(default_factory=list)


class DocumentAnalysis(BaseModel):
    """Traceable result from a single OCR analysis request."""
    source_file: str
    preprocessing: PreprocessingInfo
    pages: list[OCRPage]
    analysis: DocumentFields
    processing_ms: float = Field(ge=0)


class HealthResponse(BaseModel):
    status: str
    service: str

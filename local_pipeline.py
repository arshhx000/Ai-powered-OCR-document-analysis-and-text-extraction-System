"""Offline preprocessing, ResNet document classification, Tesseract OCR, and analysis."""
from __future__ import annotations

import os
import re
from collections import Counter
from pathlib import Path
from typing import Any

import cv2
import numpy as np
import pytesseract
import torch
from PIL import Image, ImageEnhance, ImageOps
from torchvision import models, transforms

CLASSES = ["advertisement", "email", "form", "letter", "memo", "news", "note", "report", "resume", "scientific"]
MODEL_DIR = Path(os.getenv("OCR_MODEL_DIR", "models/tobacco3482_resnet50"))
CONFIDENCE_THRESHOLD = float(os.getenv("OCR_CLASSIFICATION_THRESHOLD", "0.60"))
IMAGE_TRANSFORM = transforms.Compose([
    transforms.Resize(256), transforms.CenterCrop(224), transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])


def configure_tesseract() -> str:
    """Locate the Windows installation, allowing explicit TESSERACT_CMD override."""
    candidates = [os.getenv("TESSERACT_CMD"), r"C:\Program Files\Tesseract-OCR\tesseract.exe", r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe"]
    command = next((item for item in candidates if item and Path(item).is_file()), None)
    if command:
        pytesseract.pytesseract.tesseract_cmd = command
    try:
        return str(pytesseract.get_tesseract_version())
    except pytesseract.TesseractNotFoundError as exc:
        raise RuntimeError("Tesseract is not installed or not discoverable. Install it, or set TESSERACT_CMD to tesseract.exe.") from exc


def preprocess_image(source: Path, work_dir: Path) -> tuple[Path, list[str]]:
    """Deskew and improve a scanned image while preserving its original file."""
    with Image.open(source) as original:
        image = ImageOps.exif_transpose(original).convert("RGB")
        image = ImageEnhance.Contrast(image).enhance(1.2)
        image = ImageEnhance.Sharpness(image).enhance(1.15)
        output = work_dir / "normalized.png"
        image.save(output, "PNG")
    return output, ["EXIF orientation correction", "contrast enhancement", "sharpness enhancement"]


class DocumentClassifier:
    def __init__(self, model_dir: Path = MODEL_DIR):
        self.model_dir = model_dir
        self.model: torch.nn.Module | None = None
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        checkpoint = model_dir / "model.pt"
        if checkpoint.is_file():
            state = torch.load(checkpoint, map_location=self.device, weights_only=True)
            self.model = models.resnet50(weights=None)
            self.model.fc = torch.nn.Linear(self.model.fc.in_features, len(CLASSES))
            self.model.load_state_dict(state["model_state"] if "model_state" in state else state)
            self.model.to(self.device).eval()

    def predict(self, source: Path) -> dict[str, Any]:
        if self.model is None:
            return {"document_type": "unknown_needs_review", "confidence": 0.0, "top_predictions": [], "reason": "Local classifier model is unavailable."}
        with Image.open(source) as raw:
            tensor = IMAGE_TRANSFORM(ImageOps.exif_transpose(raw).convert("RGB")).unsqueeze(0).to(self.device)
        with torch.inference_mode():
            probabilities = torch.softmax(self.model(tensor)[0], dim=0).cpu().tolist()
        ranked = sorted(enumerate(probabilities), key=lambda item: item[1], reverse=True)
        confidence = float(ranked[0][1])
        choices = [{"document_type": CLASSES[index], "confidence": round(float(score), 4)} for index, score in ranked[:3]]
        return {"document_type": CLASSES[ranked[0][0]] if confidence >= CONFIDENCE_THRESHOLD else "unknown_needs_review", "confidence": round(confidence, 4), "top_predictions": choices, "reason": None if confidence >= CONFIDENCE_THRESHOLD else f"Confidence below {CONFIDENCE_THRESHOLD:.0%} threshold."}


def ocr_image(source: Path) -> tuple[str, float]:
    configure_tesseract()
    image = Image.open(source)
    data = pytesseract.image_to_data(image, config="--oem 3 --psm 3", output_type=pytesseract.Output.DICT)
    confidence = [float(item) for item in data["conf"] if item != "-1" and float(item) >= 0]
    return pytesseract.image_to_string(image, config="--oem 3 --psm 3").strip(), round(sum(confidence) / len(confidence) / 100, 4) if confidence else 0.0


def detect_tables(text: str) -> list[list[dict[str, str]]]:
    rows = [re.split(r"\s{2,}|\t|\s*\|\s*", line.strip()) for line in text.splitlines() if len(re.split(r"\s{2,}|\t|\s*\|\s*", line.strip())) >= 2]
    grouped: list[list[list[str]]] = []
    for row in rows:
        if not grouped or len(row) != len(grouped[-1][-1]): grouped.append([row])
        else: grouped[-1].append(row)
    return [[{f"column_{i + 1}": value for i, value in enumerate(row)} for row in group] for group in grouped if len(group) >= 2]


def _matches(pattern: str, text: str) -> list[str]: return list(dict.fromkeys(re.findall(pattern, text, flags=re.I)))


def analyze_text(text: str, prediction: dict[str, Any], ocr_confidence: float) -> dict[str, Any]:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    document_type = prediction["document_type"]
    fields: dict[str, Any] = {
        "emails": _matches(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}", text),
        "dates": _matches(r"\b(?:\d{1,2}[/-]){2}\d{2,4}\b|\b\d{1,2}\s+(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?),?\s+\d{2,4}\b", text),
        "amounts": _matches(r"(?:[$€£]\s?\d[\d,]*(?:\.\d{2})?|\b\d[\d,]*\.\d{2}\b)", text),
        "phones": _matches(r"(?:\+?\d[\d .()-]{7,}\d)", text),
        "word_count": len(re.findall(r"\b\w+\b", text)),
    }
    if document_type == "resume":
        fields["candidate_name"] = lines[0] if lines else None
        fields["skills"] = _matches(r"\b(?:Python|Java|SQL|Excel|AWS|Docker|JavaScript|C\+\+)\b", text)
    elif document_type in {"letter", "memo", "email"}:
        fields["subject"] = next((line for line in lines if re.match(r"(?:subject|re)\s*:", line, re.I)), None)
        fields["recipient"] = next((line for line in lines if re.match(r"(?:to|dear)\b", line, re.I)), None)
    elif document_type == "scientific":
        fields["title"] = lines[0] if lines else None
        fields["abstract"] = next((line for line in lines if "abstract" in line.lower()), None)
    elif document_type == "form":
        fields["form_fields"] = [line for line in lines if ":" in line or "_" in line][:30]
    elif document_type == "advertisement":
        fields["headline"] = lines[0] if lines else None
    summary = " ".join(lines[:3])[:500] or "No readable text detected."
    review = document_type == "unknown_needs_review" or ocr_confidence < 0.45
    return {"document_type": document_type, "classification_confidence": prediction["confidence"], "ocr_confidence": ocr_confidence, "needs_review": review, "review_reason": prediction.get("reason") or ("Low OCR confidence." if ocr_confidence < 0.45 else None), "summary": summary, "key_fields": fields, "tables": detect_tables(text), "top_predictions": prediction["top_predictions"]}

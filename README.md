# AI-Powered OCR Document Analysis and Text Extraction System

This application runs locally: image upload → preprocessing → Tobacco-3482
ResNet-50 classification → Tesseract OCR → deterministic text analysis → JSON/UI.
It does not send uploaded documents to an OCR API.

## Pipeline

1. **Input validation** accepts PNG, JPG, and JPEG files up to 20 MB.
2. **Preprocessing** corrects image EXIF rotation and applies mild contrast and
   sharpness enhancement. PDFs remain unchanged.
3. **Classification** uses the locally trained ResNet-50. Predictions below 60%
   return `unknown_needs_review`.
4. **Recognition and analysis** use local Tesseract plus document-aware rules for
   summaries, contacts, dates, amounts, document-type fields, and table candidates.
5. **Output** returns typed JSON with preprocessing evidence and request latency.

The analysis model must not be treated as a source of truth: verify high-impact
fields such as totals, ID numbers, and dates against the source document.

## Setup and run

Use Python 3.10 or later.

```powershell
cd "D:\Downlaod Brave\AI-Powered-Document-Extraction\ai_ocr_system"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python run_app.py
```

The dashboard is served at `http://localhost:8501`; the OpenAPI documentation is
at `http://127.0.0.1:8000/docs`.

To run only the API:

```powershell
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

## API

`POST /api/v1/analyze` takes multipart field `file` and returns this shape:

```json
{
  "source_file": "receipt.jpg",
  "preprocessing": {"applied": true, "operations": ["EXIF orientation correction"]},
  "pages": [{"page_number": 1, "markdown": "# Shop", "text": "# Shop"}],
  "analysis": {
    "document_type": "receipt",
    "detected_languages": ["en"],
    "summary": "A retail receipt.",
    "key_fields": {"total": "12.50"},
    "tables": []
  },
  "processing_ms": 943.2
}
```

## Evaluation

Rebuild all 3,482 local image/text pairs before training:

```powershell
python build_paired_manifests.py
python train_classifier.py --epochs 3 --batch-size 32 --freeze-backbone
# Optional slower full fine-tuning: python train_classifier.py --epochs 12
python evaluate_classifier.py
```

The held-out classifier report is saved to
`models/tobacco3482_resnet50/test_metrics.json` and includes test accuracy plus
per-class precision, recall, and F1.

```json
{"id":"r-001-p1","reference_text":"Total 12.50","prediction_text":"Total 12.50","latency_ms":943.2,"reference_fields":{"total":"12.50"},"prediction_fields":{"total":"12.50"}}
```

```powershell
python create_manual_review_set.py --count 150
# Human reviewers fill human_corrected_text after reading each image.
python run_ocr_evaluation.py
python evaluate.py .\data\results\tesseract_test_vs_qs_ocr.jsonl --output .\data\results\qs_baseline_comparison.json
```

The 522-row QS-OCR comparison reports latency and baseline differences only.
QS-OCR itself is Tesseract output, not human truth: do not make final CER/WER
accuracy claims until at least 100–200 test documents have human-corrected text.

### QS-OCR reference dataset

`QS-OCR-small.tar.gz` contains 3,482 text transcription files across the ten
classes above. It contains no source images or PDFs. Create reproducible,
class-stratified manifests with:

```powershell
python prepare_qs_ocr.py "D:\Downlaod Brave\QS-OCR-small.tar.gz"
```

This creates a seeded, class-stratified 70/15/15 split: 2,439 train/design
documents, 521 validation documents, and 522 held-out test documents. Use the text as
`reference_text`; you must obtain matching document images/PDFs before running
real OCR accuracy or latency evaluation.

## Security and operational boundaries

- Keep `MISTRAL_API_KEY` only in `.env` or deployment secrets; never in browser
  code or upload headers.
- Documents are sent to Mistral's API. Obtain consent and apply your retention,
  privacy, and data-residency requirements before using sensitive documents.
- This repository does not train an OCR model. Dataset use is for benchmarking or
  future fine-tuning work, subject to each dataset's terms.

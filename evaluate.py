"""Evaluate OCR predictions stored as JSONL against reference text.

Each row needs ``id``, ``reference_text``, ``prediction_text`` and
``latency_ms``. Optional dictionaries ``reference_fields`` and
``prediction_fields`` receive their own exact key/value metric.
"""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from pathlib import Path
from statistics import fmean
from typing import Any

from rapidfuzz.distance import Levenshtein


def normalize(value: str) -> str:
    """Normalize whitespace and case for consistent matching."""
    return re.sub(r"\s+", " ", value.casefold()).strip()


def words(value: str) -> list[str]:
    """Create whitespace-delimited tokens for WER and token metrics."""
    return normalize(value).split()


def flatten_fields(value: dict[str, Any], prefix: str = "") -> dict[str, str]:
    """Flatten nested output fields into normalized path/value pairs."""
    flattened: dict[str, str] = {}
    for key, item in value.items():
        path = f"{prefix}.{key}" if prefix else key
        if isinstance(item, dict):
            flattened.update(flatten_fields(item, path))
        else:
            flattened[path] = normalize(str(item))
    return flattened


def evaluate(records: list[dict[str, Any]]) -> dict[str, float | int]:
    """Compute corpus CER, WER, precision/recall/F1, exact match and latency."""
    char_distance = char_total = word_distance = word_total = exact = 0
    token_tp = token_fp = token_fn = field_tp = field_fp = field_fn = 0
    latencies: list[float] = []
    for row in records:
        reference, prediction = normalize(row["reference_text"]), normalize(row["prediction_text"])
        char_distance += Levenshtein.distance(reference, prediction)
        char_total += len(reference)
        word_distance += Levenshtein.distance(words(reference), words(prediction))
        word_total += len(words(reference))
        exact += reference == prediction
        truth, guess = Counter(words(reference)), Counter(words(prediction))
        token_tp += sum((truth & guess).values())
        token_fp += sum((guess - truth).values())
        token_fn += sum((truth - guess).values())
        ref_fields, pred_fields = flatten_fields(row.get("reference_fields", {})), flatten_fields(row.get("prediction_fields", {}))
        for key in ref_fields.keys() | pred_fields.keys():
            if key in ref_fields and key in pred_fields and ref_fields[key] == pred_fields[key]:
                field_tp += 1
            elif key in pred_fields:
                field_fp += 1
            else:
                field_fn += 1
        latencies.append(float(row["latency_ms"]))
    precision = token_tp / (token_tp + token_fp) if token_tp + token_fp else 0.0
    recall = token_tp / (token_tp + token_fn) if token_tp + token_fn else 0.0
    field_precision = field_tp / (field_tp + field_fp) if field_tp + field_fp else 0.0
    field_recall = field_tp / (field_tp + field_fn) if field_tp + field_fn else 0.0
    return {
        "samples": len(records), "cer": char_distance / char_total if char_total else 0.0,
        "wer": word_distance / word_total if word_total else 0.0,
        "token_precision": precision, "token_recall": recall,
        "token_f1": 2 * precision * recall / (precision + recall) if precision + recall else 0.0,
        "exact_match": exact / len(records) if records else 0.0,
        "field_precision": field_precision, "field_recall": field_recall,
        "field_f1": 2 * field_precision * field_recall / (field_precision + field_recall) if field_precision + field_recall else 0.0,
        "average_latency_ms_per_page": fmean(latencies) if latencies else 0.0,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Score OCR JSONL predictions.")
    parser.add_argument("input", type=Path, help="JSONL file with one page per line")
    parser.add_argument("--output", type=Path, default=Path("evaluation_report.json"))
    args = parser.parse_args()
    records = [json.loads(line) for line in args.input.read_text(encoding="utf-8").splitlines() if line.strip()]
    report = evaluate(records)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()

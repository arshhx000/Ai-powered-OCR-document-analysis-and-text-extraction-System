"""Build stratified manifests from a QS-OCR text-only archive.

The archive supplies transcriptions and labels, not source page images. Use its
test manifest as OCR ground truth only after matching rows to their source scans.
"""

from __future__ import annotations

import argparse
import json
import random
import tarfile
from collections import defaultdict
from pathlib import Path

LABEL_MAP = {
    "ADVE": "advertisement", "Email": "email", "Form": "form", "Letter": "letter",
    "Memo": "memo", "News": "news", "Note": "note", "Report": "report",
    "Resume": "resume", "Scientific": "scientific",
}


def main() -> None:
    """Extract reference-text JSONL and seeded stratified 70/15/15 manifests."""
    parser = argparse.ArgumentParser(description="Create QS-OCR split manifests.")
    parser.add_argument("archive", type=Path)
    parser.add_argument("--output-dir", type=Path, default=Path("data/qs_ocr_manifests"))
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    grouped: dict[str, list[dict[str, str]]] = defaultdict(list)
    with tarfile.open(args.archive, "r:gz") as archive:
        for member in archive.getmembers():
            if not member.isfile() or not member.name.endswith(".txt"):
                continue
            folder, _, name = member.name.partition("/")
            if folder not in LABEL_MAP or not name:
                continue
            handle = archive.extractfile(member)
            if handle is None:
                continue
            grouped[LABEL_MAP[folder]].append({
                "id": member.name.removesuffix(".txt"), "label": LABEL_MAP[folder],
                "reference_text": handle.read().decode("utf-8", errors="replace"),
            })
    splits: dict[str, list[dict[str, str]]] = {"train": [], "validation": [], "test": []}
    randomizer = random.Random(args.seed)
    for records in grouped.values():
        randomizer.shuffle(records)
        train_end, validation_end = round(len(records) * 0.70), round(len(records) * 0.85)
        splits["train"].extend(records[:train_end])
        splits["validation"].extend(records[train_end:validation_end])
        splits["test"].extend(records[validation_end:])
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for split, records in splits.items():
        path = args.output_dir / f"{split}.jsonl"
        path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in records), encoding="utf-8")
        print(f"{split}: {len(records)} documents -> {path}")


if __name__ == "__main__":
    main()

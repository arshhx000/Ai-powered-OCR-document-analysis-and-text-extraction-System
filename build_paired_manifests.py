"""Create local image/text manifests for every Tobacco-3482 document.

The QS-OCR text is a Tesseract-era baseline, not verified ground truth.  Paths
written by this script are absolute Windows paths so a manifest is runnable
outside Colab.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--splits", type=Path, default=Path("data/qs_ocr_manifests"))
    parser.add_argument("--images", type=Path, default=Path("data/tobacco3482"))
    parser.add_argument("--texts", type=Path, default=Path("data/QS-OCR-small"))
    parser.add_argument("--output", type=Path, default=Path("data/paired_manifests_local"))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    total = 0
    for split in ("train", "validation", "test"):
        paired: list[dict] = []
        missing: list[str] = []
        for row in read_jsonl(args.splits / f"{split}.jsonl"):
            source_id = Path(row["id"])
            # Some dataset identifiers contain dots (for example ``tob09314.17``),
            # so append the real extension instead of replacing the final suffix.
            image = Path(f"{args.images / source_id}.jpg").resolve()
            text = Path(f"{args.texts / source_id}.txt").resolve()
            if not image.is_file() or not text.is_file():
                missing.append(row["id"])
                continue
            paired.append({
                "id": row["id"], "label": row["label"],
                "image_path": str(image), "baseline_text_path": str(text),
                "reference_text": text.read_text(encoding="utf-8", errors="replace"),
            })
        if missing:
            raise SystemExit(f"{split}: {len(missing)} unpaired files (for example {missing[:3]})")
        out = args.output / f"{split}.jsonl"
        out.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in paired), encoding="utf-8")
        total += len(paired)
        print(f"{split}: {len(paired)} paired records -> {out.resolve()}")
    print(f"total: {total}")


if __name__ == "__main__":
    main()

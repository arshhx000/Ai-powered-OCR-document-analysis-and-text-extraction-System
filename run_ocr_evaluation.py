"""Run local Tesseract on every held-out image and write comparison records.

The resulting QS-OCR comparison is diagnostic only.  It must not be reported as
CER/WER accuracy until ``reference_text`` has been manually corrected.
"""
from __future__ import annotations
import argparse, json, time
from pathlib import Path
from local_pipeline import ocr_image, preprocess_image

def main():
    p=argparse.ArgumentParser(); p.add_argument("--manifest",type=Path,default=Path("data/paired_manifests_local/test.jsonl")); p.add_argument("--output",type=Path,default=Path("data/results/tesseract_test_vs_qs_ocr.jsonl")); args=p.parse_args(); args.output.parent.mkdir(parents=True,exist_ok=True)
    rows=[json.loads(x) for x in args.manifest.read_text(encoding="utf-8").splitlines() if x.strip()]
    with args.output.open("w",encoding="utf-8") as target:
        for number,row in enumerate(rows,1):
            started=time.perf_counter(); image=Path(row["image_path"])
            # Evaluation uses source scans; the production API additionally normalizes uploads.
            prediction, confidence=ocr_image(image)
            target.write(json.dumps({"id":row["id"],"label":row["label"],"reference_text":row["reference_text"],"prediction_text":prediction,"latency_ms":round((time.perf_counter()-started)*1000,2),"ocr_confidence":confidence,"reference_source":"QS-OCR Tesseract baseline; not human-corrected"},ensure_ascii=False)+"\n")
            print(f"{number}/{len(rows)} {row['id']}")
    print(f"wrote {args.output}")
if __name__=="__main__": main()

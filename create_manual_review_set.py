"""Create a stratified 150-document human-transcription review queue."""
from __future__ import annotations
import argparse,json,random
from collections import defaultdict
from pathlib import Path

def main():
 p=argparse.ArgumentParser();p.add_argument("--manifest",type=Path,default=Path("data/paired_manifests_local/test.jsonl"));p.add_argument("--output",type=Path,default=Path("data/manual_review_150.jsonl"));p.add_argument("--count",type=int,default=150);p.add_argument("--seed",type=int,default=42);args=p.parse_args()
 rows=[json.loads(x) for x in args.manifest.read_text(encoding="utf-8").splitlines() if x.strip()]; groups=defaultdict(list)
 for row in rows: groups[row["label"]].append(row)
 rnd=random.Random(args.seed); chosen=[]
 for group in groups.values(): rnd.shuffle(group);chosen.extend(group[:args.count//len(groups)])
 for row in chosen: row["human_corrected_text"]="";row["review_status"]="pending";row["instructions"]="Transcribe from image_path, correcting QS-OCR baseline; do not copy reference_text without visual verification."
 args.output.write_text("".join(json.dumps(row,ensure_ascii=False)+"\n" for row in chosen),encoding="utf-8");print(f"created {len(chosen)} records at {args.output}")
if __name__=="__main__":main()

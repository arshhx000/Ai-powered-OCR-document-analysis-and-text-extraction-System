"""Report held-out classifier accuracy and per-class precision/recall/F1."""
from __future__ import annotations
import argparse,json
from pathlib import Path
from sklearn.metrics import classification_report, accuracy_score
from torch.utils.data import DataLoader
from train_classifier import ManifestDataset
from local_pipeline import CLASSES, DocumentClassifier
def main():
 p=argparse.ArgumentParser();p.add_argument("--manifest",type=Path,default=Path("data/paired_manifests_local/test.jsonl"));p.add_argument("--output",type=Path,default=Path("models/tobacco3482_resnet50/test_metrics.json"));args=p.parse_args(); model=DocumentClassifier();
 if model.model is None: raise SystemExit("No trained model at models/tobacco3482_resnet50/model.pt")
 truth=[];pred=[]
 for row in [json.loads(x) for x in args.manifest.read_text(encoding="utf-8").splitlines() if x.strip()]: truth.append(row["label"]); pred.append(model.predict(Path(row["image_path"]))["top_predictions"][0]["document_type"])
 report={"test_accuracy":accuracy_score(truth,pred),"per_class":classification_report(truth,pred,labels=CLASSES,output_dict=True,zero_division=0)};args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(report,indent=2)+"\n");print(json.dumps(report,indent=2))
if __name__=="__main__":main()

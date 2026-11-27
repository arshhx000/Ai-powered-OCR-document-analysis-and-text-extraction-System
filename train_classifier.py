"""Train a reproducible ResNet-50 classifier on the local paired manifests."""
from __future__ import annotations
import argparse, json, random
from pathlib import Path
import numpy as np
import torch
from PIL import Image, ImageOps
from torch import nn
from torch.utils.data import DataLoader, Dataset
from torchvision import models, transforms
from local_pipeline import CLASSES, IMAGE_TRANSFORM

class ManifestDataset(Dataset):
    def __init__(self, manifest: Path, train: bool = False):
        self.rows = [json.loads(x) for x in manifest.read_text(encoding="utf-8").splitlines() if x.strip()]
        self.transform = transforms.Compose([transforms.Resize(256), transforms.RandomResizedCrop(224, scale=(.8, 1.0)), transforms.RandomRotation(4), transforms.ToTensor(), transforms.Normalize([.485,.456,.406],[.229,.224,.225])]) if train else IMAGE_TRANSFORM
    def __len__(self): return len(self.rows)
    def __getitem__(self, index):
        row = self.rows[index]
        with Image.open(row["image_path"]) as image: tensor = self.transform(ImageOps.exif_transpose(image).convert("RGB"))
        return tensor, CLASSES.index(row["label"])

def score(model, loader, device):
    actual, predicted = [], []
    model.eval()
    with torch.inference_mode():
        for x,y in loader:
            actual += y.tolist(); predicted += model(x.to(device)).argmax(1).cpu().tolist()
    return sum(a == b for a,b in zip(actual,predicted)) / len(actual)

def main():
    p=argparse.ArgumentParser(); p.add_argument("--manifests",type=Path,default=Path("data/paired_manifests_local")); p.add_argument("--output",type=Path,default=Path("models/tobacco3482_resnet50")); p.add_argument("--epochs",type=int,default=12); p.add_argument("--batch-size",type=int,default=16); p.add_argument("--workers",type=int,default=0); p.add_argument("--seed",type=int,default=42); p.add_argument("--freeze-backbone",action="store_true",help="Train only the ImageNet-pretrained classification head."); args=p.parse_args()
    random.seed(args.seed); np.random.seed(args.seed); torch.manual_seed(args.seed)
    device=torch.device("cuda" if torch.cuda.is_available() else "cpu"); train=DataLoader(ManifestDataset(args.manifests/"train.jsonl",True),args.batch_size,shuffle=True,num_workers=args.workers); valid=DataLoader(ManifestDataset(args.manifests/"validation.jsonl"),args.batch_size,num_workers=args.workers)
    try: model=models.resnet50(weights=models.ResNet50_Weights.DEFAULT)
    except Exception as exc: print(f"Pretrained weights unavailable ({exc}); training from random initialization."); model=models.resnet50(weights=None)
    model.fc=nn.Linear(model.fc.in_features,len(CLASSES))
    if args.freeze_backbone:
        for parameter in model.parameters(): parameter.requires_grad=False
        for parameter in model.fc.parameters(): parameter.requires_grad=True
    model.to(device); opt=torch.optim.AdamW((p for p in model.parameters() if p.requires_grad),lr=2e-4,weight_decay=1e-4); loss_fn=nn.CrossEntropyLoss(); best=0.0; args.output.mkdir(parents=True,exist_ok=True)
    for epoch in range(1,args.epochs+1):
        model.train()
        for x,y in train:
            opt.zero_grad(); loss=loss_fn(model(x.to(device)),y.to(device)); loss.backward(); opt.step()
        accuracy=score(model,valid,device); print(f"epoch {epoch}/{args.epochs}: validation_accuracy={accuracy:.4f}")
        if accuracy>=best: best=accuracy; torch.save({"model_state":model.state_dict(),"classes":CLASSES,"validation_accuracy":accuracy},args.output/"model.pt")
    (args.output/"metadata.json").write_text(json.dumps({"architecture":"resnet50","classes":CLASSES,"validation_accuracy":best,"train_samples":len(train.dataset),"validation_samples":len(valid.dataset)},indent=2)+"\n")
    print(f"saved {args.output/'model.pt'}")
if __name__=="__main__": main()

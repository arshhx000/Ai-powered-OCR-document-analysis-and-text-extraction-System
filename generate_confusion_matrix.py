"""Create a presentation-ready confusion matrix from the held-out test split."""
from __future__ import annotations
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from local_pipeline import CLASSES, DocumentClassifier

MANIFEST = Path("data/paired_manifests_local/test.jsonl")
OUTPUT = Path("public/results_confusion_matrix.png")

def font(size: int, bold: bool = False):
    candidates = [r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf", r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf"]
    for path in candidates:
        if Path(path).is_file(): return ImageFont.truetype(path, size)
    return ImageFont.load_default()

def main():
    rows = [json.loads(x) for x in MANIFEST.read_text(encoding="utf-8").splitlines() if x.strip()]
    model = DocumentClassifier()
    if model.model is None: raise SystemExit("Missing trained model checkpoint.")
    matrix = [[0 for _ in CLASSES] for _ in CLASSES]
    for index, row in enumerate(rows, 1):
        actual = CLASSES.index(row["label"])
        predicted = model.predict(Path(row["image_path"]))["top_predictions"][0]["document_type"]
        matrix[actual][CLASSES.index(predicted)] += 1
        print(f"{index}/{len(rows)}")
    total = sum(sum(row) for row in matrix); correct = sum(matrix[i][i] for i in range(len(CLASSES)))
    canvas = Image.new("RGB", (2200, 1550), "#FFFFFF"); draw = ImageDraw.Draw(canvas)
    draw.rectangle((0,0,2200,190), fill="#102A43")
    draw.text((110,45), "Results  Confusion Matrix", font=font(52, True), fill="white")
    draw.text((112,118), f"ResNet 50  Held out Tobacco 3482 test split  n = {total}  accuracy = {correct / total:.1%}", font=font(24), fill="#D9EAF7")
    x0,y0,cell = 420,300,115
    max_count = max(max(row) for row in matrix)
    short = ["Ad", "Em", "Fo", "Le", "Me", "Ne", "No", "Re", "Rs", "Sc"]
    draw.text((x0 + 350, 235), "Predicted class", font=font(25, True), fill="#243B53")
    draw.text((115, y0 + 340), "Actual\nclass", font=font(25, True), fill="#243B53", spacing=5)
    for j,label in enumerate(short):
        draw.text((x0 + j*cell + 34, y0-42), label, font=font(22, True), fill="#243B53")
    for i,label in enumerate(short):
        draw.text((x0-55, y0+i*cell+38), label, font=font(22, True), fill="#243B53")
        for j,value in enumerate(matrix[i]):
            intensity = value/max_count if max_count else 0
            r=int(234 - 190*intensity); g=int(241 - 124*intensity); b=int(248 - 70*intensity)
            box=(x0+j*cell,y0+i*cell,x0+(j+1)*cell,y0+(i+1)*cell)
            draw.rectangle(box,fill=(r,g,b),outline="#FFFFFF",width=2)
            label_text=str(value)
            fill="white" if intensity>.55 else "#102A43"
            bbox=draw.textbbox((0,0),label_text,font=font(27,True)); tw=bbox[2]-bbox[0]; th=bbox[3]-bbox[1]
            draw.text((box[0]+(cell-tw)/2,box[1]+(cell-th)/2-3),label_text,font=font(27,True),fill=fill)
    legend="Ad Advertisement   Em Email   Fo Form   Le Letter   Me Memo   Ne News   No Note   Re Report   Rs Resume   Sc Scientific"
    draw.text((125, 1490), legend, font=font(20), fill="#486581")
    OUTPUT.parent.mkdir(parents=True,exist_ok=True); canvas.save(OUTPUT, "PNG", optimize=True)
    print(OUTPUT.resolve())

if __name__ == "__main__": main()

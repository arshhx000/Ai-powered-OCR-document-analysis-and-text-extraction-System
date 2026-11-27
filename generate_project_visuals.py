"""Create report figures based only on actual project configuration and metrics."""
from pathlib import Path
import json
from collections import Counter
from PIL import Image, ImageDraw, ImageFont

OUT=Path("public/project_visuals"); OUT.mkdir(parents=True,exist_ok=True)
W,H=1600,900; NAVY=(20,49,80); BLUE=(43,113,166); LIGHT=(232,241,248); GRID=(205,218,230); ORANGE=(223,122,33); GREEN=(45,140,95); RED=(194,72,72); GRAY=(85,98,112)

def font(size,bold=False):
    for path in [r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf"]:
        if Path(path).is_file(): return ImageFont.truetype(path,size)
    return ImageFont.load_default()
def base(title, subtitle):
    im=Image.new("RGB",(W,H),"white");d=ImageDraw.Draw(im);d.rectangle((0,0,W,125),fill=NAVY);d.text((64,32),title,font=font(42,True),fill="white");d.text((67,87),subtitle,font=font(20),fill=(215,231,245));return im,d
def save(im,name): im.save(OUT/name,"PNG",optimize=True)
def centered(d,box,text,fill=NAVY,size=24):
    bb=d.textbbox((0,0),text,font=font(size,True));d.text(((box[0]+box[2]-(bb[2]-bb[0]))/2,(box[1]+box[3]-(bb[3]-bb[1]))/2-5),text,font=font(size,True),fill=fill)
def node(d,x,y,w,h,title,body,color=BLUE):
    d.rounded_rectangle((x,y,x+w,y+h),radius=20,fill=LIGHT,outline=color,width=4); centered(d,(x,y,x+w,y+45),title,NAVY,25); 
    for k,line in enumerate(body):
        bb=d.textbbox((0,0),line,font=font(19));d.text((x+(w-(bb[2]-bb[0]))/2,y+58+k*25),line,font=font(19),fill=GRAY)
def arrow(d,x1,y1,x2,y2):
    d.line((x1,y1,x2,y2),fill=BLUE,width=6); ang=0 if x2>=x1 else 180;d.polygon([(x2,y2),(x2-20,y2-11),(x2-20,y2+11)],fill=BLUE)

def pipeline():
    im,d=base("End to End Local OCR Pipeline","Actual project flow from upload to JSON and Streamlit output")
    items=[("Image upload",["PNG / JPG / JPEG"]),("Preprocessing",["EXIF correction","contrast and sharpness"]),("ResNet 50",["10 class prediction","confidence score"]),("Tesseract OCR",["local text extraction","OCR confidence"]),("Text analysis",["fields, summary","table candidates"]),("JSON and UI",["FastAPI response","Streamlit display"])]
    x=45
    for i,(title,body) in enumerate(items):
        node(d,x,340,210,145,title,body,GREEN if i==2 else BLUE)
        if i<len(items)-1: arrow(d,x+210,412,x+235,412)
        x+=255
    d.text((135,690),"Review control: classification confidence below 60% or OCR confidence below 45% returns unknown_needs_review.",font=font(28,True),fill=RED)
    save(im,"01_project_pipeline.png")
def dataset_split():
    im,d=base("Dataset Split","All 3,482 locally paired Tobacco 3482 images and QS OCR text files")
    vals=[("Train",2439,BLUE),("Validation",521,ORANGE),("Test",522,GREEN)]; x0,y0,x1,y1=230,220,1370,680; maxv=2500
    for i,(label,val,color) in enumerate(vals):
        x=x0+i*365+65; bh=int(val/maxv*360); d.rectangle((x,y1-bh,x+180,y1),fill=color);d.text((x+42,y1-bh-46),f"{val:,}",font=font(28,True),fill=NAVY);d.text((x+30,y1+28),label,font=font(27,True),fill=NAVY)
    d.line((x0,y1,x1,y1),fill=NAVY,width=3);d.text((390,760),"70% train     15% validation     15% held out test",font=font(30,True),fill=GRAY);save(im,"02_dataset_split.png")
def training_comparison():
    im,d=base("Classifier Improvement After Fine Tuning","Held out test accuracy improved after training the full ResNet 50 backbone")
    vals=[("Frozen backbone\n3 epochs",52.30,ORANGE),("Full fine tuning\n12 epochs",73.56,GREEN)]; x0,y0,x1,y1=220,220,1380,700
    for i,(label,val,color) in enumerate(vals):
        x=420+i*430;bh=int(val/100*400);d.rectangle((x,y1-bh,x+250,y1),fill=color);d.text((x+52,y1-bh-55),f"{val:.2f}%",font=font(35,True),fill=NAVY)
        for k,line in enumerate(label.split("\n")):d.text((x+20,y1+30+k*32),line,font=font(25,True),fill=NAVY)
    d.line((x0,y1,x1,y1),fill=NAVY,width=3);d.text((380,800),"Accuracy gain: 21.26 percentage points",font=font(30,True),fill=GRAY);save(im,"03_training_comparison.png")
def per_class():
    report=json.loads(Path("models/tobacco3482_resnet50/test_metrics.json").read_text()); m=report["per_class"]
    labels=["Ad","Em","Fo","Le","Me","Ne","No","Re","Rs","Sc"]; names=["advertisement","email","form","letter","memo","news","note","report","resume","scientific"]
    im,d=base("Per Class F1 Score","Final held out test results by document type; macro F1 = 0.733")
    x0,y0,x1,y1=150,210,1470,700
    for i,(short,name) in enumerate(zip(labels,names)):
        val=m[name]["f1-score"];x=x0+i*126+18;bh=int(val*410);d.rectangle((x,y1-bh,x+68,y1),fill=GREEN if val>=.7 else ORANGE if val>=.55 else RED);d.text((x-4,y1-bh-38),f"{val:.2f}",font=font(17,True),fill=NAVY);d.text((x+12,y1+20),short,font=font(20,True),fill=NAVY)
    d.line((x0,y1,x1,y1),fill=NAVY,width=3);d.text((180,775),"Ad Advertisement  Em Email  Fo Form  Le Letter  Me Memo  Ne News  No Note  Re Report  Rs Resume  Sc Scientific",font=font(19),fill=GRAY);save(im,"04_per_class_f1.png")
def precision_recall():
    report=json.loads(Path("models/tobacco3482_resnet50/test_metrics.json").read_text()); m=report["per_class"]
    vals=[("Macro precision",m["macro avg"]["precision"],BLUE),("Macro recall",m["macro avg"]["recall"],ORANGE),("Macro F1",m["macro avg"]["f1-score"],GREEN),("Weighted F1",m["weighted avg"]["f1-score"],(128,88,160))]
    im,d=base("Overall Classification Metrics","Final evaluation on 522 held out images")
    x0,y0,x1,y1=170,220,1430,690
    for i,(label,val,color) in enumerate(vals):
        x=x0+i*290+40;bh=int(val*390);d.rectangle((x,y1-bh,x+160,y1),fill=color);d.text((x+24,y1-bh-48),f"{val:.3f}",font=font(28,True),fill=NAVY);d.text((x,y1+30),label,font=font(20,True),fill=NAVY)
    d.line((x0,y1,x1,y1),fill=NAVY,width=3);d.text((440,790),"Test accuracy: 0.736",font=font(32,True),fill=GRAY);save(im,"05_overall_metrics.png")
def review_routing():
    im,d=base("Confidence Aware Review Routing","The application avoids presenting uncertain classifications as reliable")
    node(d,150,330,270,145,"Classification",["top softmax score"],BLUE);node(d,665,220,270,145,"Document type",["confidence at least 60%"],GREEN);node(d,665,510,270,145,"Needs review",["below 60% confidence"],RED);node(d,1180,330,270,145,"Text analysis",["OCR and structured fields"],BLUE)
    arrow(d,420,402,640,292);arrow(d,420,402,640,582);arrow(d,935,292,1155,402);arrow(d,935,582,1155,402);d.text((500,270),"confident",font=font(20,True),fill=GREEN);d.text((490,560),"uncertain",font=font(20,True),fill=RED);save(im,"06_review_routing.png")
def system_architecture():
    im,d=base("Local Application Architecture","FastAPI backend, trained model, Tesseract OCR, and Streamlit interface")
    node(d,120,360,250,145,"Streamlit",["upload and preview","result display"],BLUE);node(d,530,360,250,145,"FastAPI",["validation","orchestration"],GREEN);node(d,940,235,280,130,"ResNet 50",["model.pt","document type"],ORANGE);node(d,940,520,280,130,"Tesseract OCR",["local text","word confidence"],ORANGE);node(d,1320,360,210,145,"JSON",["fields","tables"],BLUE)
    arrow(d,370,432,505,432);arrow(d,780,432,915,300);arrow(d,780,432,915,585);arrow(d,1220,300,1295,432);arrow(d,1220,585,1295,432);save(im,"07_system_architecture.png")

for fn in [pipeline,dataset_split,training_comparison,per_class,precision_recall,review_routing,system_architecture]:fn()
print(OUT.resolve())

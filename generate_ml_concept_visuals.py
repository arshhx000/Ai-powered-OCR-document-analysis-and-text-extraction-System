"""Create clearly labelled illustrative ML concept visuals for the report appendix."""
from pathlib import Path
from math import cos, sin, pi
from PIL import Image, ImageDraw, ImageFont

OUT = Path("public/ml_concepts")
W,H = 1600,900
NAVY=(20,49,80); BLUE=(43,113,166); LIGHT=(232,241,248); GRID=(205,218,230); ORANGE=(223,122,33); GREEN=(45,140,95); RED=(194,72,72); GRAY=(85,98,112)

def f(size,bold=False):
    paths=[r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf", r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf"]
    for p in paths:
        if Path(p).is_file(): return ImageFont.truetype(p,size)
    return ImageFont.load_default()

def base(title, subtitle="Illustrative concept figure - not a project result"):
    im=Image.new("RGB",(W,H),"white"); d=ImageDraw.Draw(im)
    d.rectangle((0,0,W,120),fill=NAVY); d.text((65,32),title,font=f(42,True),fill="white"); d.text((68,87),subtitle,font=f(20),fill=(215,231,245))
    return im,d

def axes(d, box, xlab="Input", ylab="Target"):
    x0,y0,x1,y1=box
    for i in range(1,5):
        x=x0+(x1-x0)*i/5; y=y0+(y1-y0)*i/5
        d.line((x,y0,x,y1),fill=GRID,width=2); d.line((x0,y,x1,y),fill=GRID,width=2)
    d.line((x0,y1,x1,y1),fill=NAVY,width=3); d.line((x0,y0,x0,y1),fill=NAVY,width=3)
    d.text((x1-45,y1+22),xlab,font=f(19),fill=GRAY); d.text((x0-52,y0-30),ylab,font=f(19),fill=GRAY)

def save(im,name): OUT.mkdir(parents=True,exist_ok=True); im.save(OUT/name,"PNG",optimize=True)

def simple_linear():
    im,d=base("Simple Linear Regression","y = beta0 + beta1 x; a line fitted to one explanatory variable")
    box=(180,210,1420,720); axes(d,box,"Feature x","Value y")
    x0,y0,x1,y1=box
    pts=[(.08,.74),(.17,.65),(.25,.62),(.34,.51),(.42,.48),(.53,.41),(.65,.29),(.74,.24),(.84,.17),(.93,.13)]
    for x,y in pts: d.ellipse((x0+x*(x1-x0)-10,y0+y*(y1-y0)-10,x0+x*(x1-x0)+10,y0+y*(y1-y0)+10),fill=BLUE)
    d.line((x0+30,y1-55,x1-35,y0+45),fill=ORANGE,width=7); d.text((1120,260),"Fitted line",font=f(24,True),fill=ORANGE)
    d.text((180,790),"Use case: estimate a continuous outcome from one numeric feature.",font=f(25),fill=NAVY); save(im,"01_simple_linear_regression.png")

def multiple_linear():
    im,d=base("Multiple Linear Regression","y = beta0 + beta1 x1 + beta2 x2 + ...; multiple features contribute to one continuous outcome")
    d.rounded_rectangle((115,210,510,650),radius=20,fill=LIGHT,outline=BLUE,width=3); d.rounded_rectangle((1090,330,1485,530),radius=20,fill=(230,246,238),outline=GREEN,width=3)
    inputs=[("Feature x1",285),("Feature x2",405),("Feature x3",525)]
    for text,y in inputs:
        d.rounded_rectangle((190,y-42,435,y+42),radius=14,fill="white",outline=BLUE,width=2); d.text((230,y-14),text,font=f(25,True),fill=NAVY); d.line((510,y,1040,430),fill=BLUE,width=4)
    d.polygon([(1000,350),(1080,430),(1000,510)],fill=BLUE); d.text((1145,380),"Prediction y",font=f(29,True),fill=NAVY); d.text((1150,425),"continuous value",font=f(21),fill=GRAY)
    d.text((165,760),"Each coefficient estimates the independent contribution of a feature while other features are held constant.",font=f(24),fill=NAVY); save(im,"02_multiple_linear_regression.png")

def polynomial():
    im,d=base("Polynomial Regression","A curved function captures non-linear patterns while retaining a regression objective")
    box=(180,210,1420,720); axes(d,box,"Feature x","Value y"); x0,y0,x1,y1=box
    pts=[(.05,.75),(.16,.61),(.27,.48),(.38,.39),(.50,.35),(.61,.39),(.72,.50),(.83,.65),(.94,.78)]
    for x,y in pts: d.ellipse((x0+x*(x1-x0)-10,y0+y*(y1-y0)-10,x0+x*(x1-x0)+10,y0+y*(y1-y0)+10),fill=BLUE)
    curve=[]
    for i in range(101):
        x=i/100; y=.34+1.8*(x-.5)**2; curve.append((x0+x*(x1-x0),y0+y*(y1-y0)))
    d.line(curve,fill=ORANGE,width=7,joint="curve"); d.text((1020,275),"Quadratic fit",font=f(24,True),fill=ORANGE); d.text((180,790),"Use only after checking whether a linear relationship is inadequate.",font=f(25),fill=NAVY); save(im,"03_polynomial_regression.png")

def residuals():
    im,d=base("Residual Plot","Residual = observed value - predicted value; random scatter around zero is desirable")
    box=(180,210,1420,720); axes(d,box,"Predicted value","Residual"); x0,y0,x1,y1=box; mid=(y0+y1)//2
    d.line((x0,mid,x1,mid),fill=RED,width=4)
    vals=[-.11,.08,-.04,.13,-.09,.03,.11,-.06,.02,-.12,.06,.01]
    for i,v in enumerate(vals):
        x=x0+70+i*(x1-x0-140)/(len(vals)-1); y=mid-v*1250; d.ellipse((x-11,y-11,x+11,y+11),fill=BLUE)
    d.text((1190,mid-42),"Zero line",font=f(22,True),fill=RED); d.text((180,790),"Patterns, curves, or changing spread may indicate a poorly specified regression model.",font=f(25),fill=NAVY); save(im,"04_residual_plot.png")

def actual_predicted():
    im,d=base("Actual Versus Predicted","Points close to the diagonal indicate predictions that are close to observed values")
    box=(180,210,1420,720); axes(d,box,"Actual value","Predicted value"); x0,y0,x1,y1=box
    d.line((x0,y1,x1,y0),fill=ORANGE,width=5)
    vals=[(.08,.11),(.17,.15),(.27,.30),(.35,.31),(.44,.48),(.54,.50),(.65,.69),(.75,.71),(.84,.88),(.94,.91)]
    for x,y in vals: d.ellipse((x0+x*(x1-x0)-10,y1-y*(y1-y0)-10,x0+x*(x1-x0)+10,y1-y*(y1-y0)+10),fill=BLUE)
    d.text((1040,290),"Ideal prediction line",font=f(22,True),fill=ORANGE); d.text((180,790),"This diagnostic is meaningful only for continuous-value prediction tasks.",font=f(25),fill=NAVY); save(im,"05_actual_vs_predicted.png")

def tree():
    im,d=base("Decision Tree Classification","A tree splits examples by feature tests; this is a conceptual baseline, not the project model")
    nodes=[((800,220),"Document\ndensity?"),((480,440),"Has form\nfields?"),((1120,440),"Has sender\nand date?"),((340,650),"Form"),((620,650),"Report"),((980,650),"Letter"),((1260,650),"Memo")]
    for (x,y),label in nodes:
        r=70 if "\n" in label else 58; d.ellipse((x-r,y-r,x+r,y+r),fill=LIGHT,outline=BLUE,width=3); lines=label.split("\n")
        for k,line in enumerate(lines):
            bb=d.textbbox((0,0),line,font=f(20,True)); d.text((x-(bb[2]-bb[0])/2,y-18+k*24),line,font=f(20,True),fill=NAVY)
    for a,b in [((800,290),(480,370)),((800,290),(1120,370)),((480,510),(340,592)),((480,510),(620,592)),((1120,510),(980,592)),((1120,510),(1260,592))]: d.line((*a,*b),fill=GRAY,width=4)
    d.text((180,790),"Decision trees use entropy or information gain to choose splits during training.",font=f(25),fill=NAVY); save(im,"06_decision_tree.png")

def knn():
    im,d=base("K Nearest Neighbors","Classification by the labels of nearby training examples in a feature space")
    box=(180,210,1420,720); axes(d,box,"Feature 1","Feature 2"); x0,y0,x1,y1=box
    blue=[(.2,.72),(.28,.63),(.35,.68),(.3,.52),(.42,.58)]; orange=[(.68,.25),(.75,.35),(.80,.22),(.88,.30),(.72,.15)]
    for pts,col in [(blue,BLUE),(orange,ORANGE)]:
        for x,y in pts: d.ellipse((x0+x*(x1-x0)-12,y0+y*(y1-y0)-12,x0+x*(x1-x0)+12,y0+y*(y1-y0)+12),fill=col)
    q=(x0+.49*(x1-x0),y0+.48*(y1-y0)); d.ellipse((q[0]-16,q[1]-16,q[0]+16,q[1]+16),fill=GREEN,outline=NAVY,width=3)
    for x,y in blue[:3]: d.line((*q,x0+x*(x1-x0),y0+y*(y1-y0)),fill=GREEN,width=3)
    d.text((180,790),"The query is assigned from the majority label among its k closest neighbors under a distance metric.",font=f(24),fill=NAVY); save(im,"07_knn_distance.png")

def pca():
    im,d=base("Principal Component Analysis","PCA projects high-dimensional observations onto orthogonal directions of greatest variance")
    box=(180,210,1420,720); axes(d,box,"Principal component 1","Principal component 2"); x0,y0,x1,y1=box
    for i in range(18):
        x=.18+i*.037; y=.70-i*.024+(.035 if i%3==0 else -.018); d.ellipse((x0+x*(x1-x0)-9,y0+y*(y1-y0)-9,x0+x*(x1-x0)+9,y0+y*(y1-y0)+9),fill=BLUE)
    d.line((x0+160,y1-110,x1-180,y0+110),fill=ORANGE,width=6); d.line((x0+710,y0+220,x0+920,y1-190),fill=GREEN,width=5)
    d.text((1030,260),"PC1",font=f(23,True),fill=ORANGE); d.text((875,585),"PC2",font=f(23,True),fill=GREEN); d.text((180,790),"PCA is useful for visualization and feature reduction, but was not used by the ResNet-50 classifier.",font=f(23),fill=NAVY); save(im,"08_pca.png")

def svm():
    im,d=base("Support Vector Machine Margin","An SVM chooses a separating hyperplane with maximum margin between classes")
    box=(180,210,1420,720); axes(d,box,"Feature 1","Feature 2"); x0,y0,x1,y1=box
    for x,y in [(.18,.22),(.29,.28),(.22,.36),(.34,.18),(.42,.33)]: d.ellipse((x0+x*(x1-x0)-12,y0+y*(y1-y0)-12,x0+x*(x1-x0)+12,y0+y*(y1-y0)+12),fill=BLUE)
    for x,y in [(.62,.72),(.72,.68),(.80,.80),(.86,.64),(.68,.84)]: d.rectangle((x0+x*(x1-x0)-10,y0+y*(y1-y0)-10,x0+x*(x1-x0)+10,y0+y*(y1-y0)+10),fill=ORANGE)
    d.line((x0+470,y1,x0+900,y0),fill=GREEN,width=6); d.line((x0+405,y1,x0+835,y0),fill=GRAY,width=3); d.line((x0+535,y1,x0+965,y0),fill=GRAY,width=3)
    d.text((180,790),"Support vectors closest to the boundary determine the margin and decision boundary.",font=f(25),fill=NAVY); save(im,"09_svm_margin.png")

def ann():
    im,d=base("Artificial Neural Network","A feed-forward network transforms inputs through hidden layers into an output prediction")
    layers=[(300,5,"Input"),(690,6,"Hidden 1"),(1010,5,"Hidden 2"),(1330,3,"Output")]
    positions=[]
    for x,n,label in layers:
        ys=[250+i*(410/(n-1)) for i in range(n)]; positions.append([(x,y) for y in ys]); d.text((x-43,180),label,font=f(22,True),fill=NAVY)
    for li in range(len(positions)-1):
        for a in positions[li]:
            for b in positions[li+1]: d.line((*a,*b),fill=(185,204,219),width=2)
    for li,layer in enumerate(positions):
        for x,y in layer: d.ellipse((x-20,y-20,x+20,y+20),fill=BLUE if li<3 else ORANGE,outline=NAVY,width=2)
    d.text((180,790),"ResNet-50 is a deep convolutional neural network with residual connections, not this simple fully connected example.",font=f(22),fill=NAVY); save(im,"10_ann_layers.png")

for function in [simple_linear,multiple_linear,polynomial,residuals,actual_predicted,tree,knn,pca,svm,ann]: function()
print(OUT.resolve())

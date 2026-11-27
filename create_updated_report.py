from pathlib import Path
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

OUT = Path("AI_Powered_OCR_Project_Report_Updated.docx")
NAVY = "17365D"
PALE = "EAF1F8"
GRID = "D9D9D9"

def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr(); shd = OxmlElement("w:shd"); shd.set(qn("w:fill"), fill); tcPr.append(shd)

def borders(table):
    tblPr = table._tbl.tblPr; elem = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = OxmlElement(f"w:{edge}"); tag.set(qn("w:val"), "single"); tag.set(qn("w:sz"), "4"); tag.set(qn("w:color"), GRID); elem.append(tag)
    tblPr.append(elem)

def set_cell(cell, text, bold=False, color=None, align=None):
    cell.text = ""; p = cell.paragraphs[0]
    if align is not None: p.alignment = align
    r = p.add_run(str(text)); r.bold = bold; r.font.name = "Aptos"; r._element.rPr.rFonts.set(qn("w:ascii"), "Aptos"); r._element.rPr.rFonts.set(qn("w:hAnsi"), "Aptos")
    r.font.size = Pt(9.5)
    if color: r.font.color.rgb = RGBColor.from_string(color)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER

def table(doc, headers, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers)); t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.style = "Table Grid"; borders(t)
    for i,h in enumerate(headers):
        shade(t.rows[0].cells[i], NAVY); set_cell(t.rows[0].cells[i], h, True, "FFFFFF", WD_ALIGN_PARAGRAPH.CENTER)
    for n,row in enumerate(rows):
        cells=t.add_row().cells
        for i,v in enumerate(row):
            if n % 2: shade(cells[i], PALE)
            set_cell(cells[i], v, align=WD_ALIGN_PARAGRAPH.CENTER if i and len(str(v)) < 12 else WD_ALIGN_PARAGRAPH.LEFT)
    if widths:
        for row in t.rows:
            for cell,w in zip(row.cells,widths): cell.width=Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(3)
    return t

def para(doc, text, bold_lead=None):
    p=doc.add_paragraph(); p.paragraph_format.space_after=Pt(7); p.paragraph_format.line_spacing=1.16
    if bold_lead and text.startswith(bold_lead):
        r=p.add_run(bold_lead); r.bold=True; p.add_run(text[len(bold_lead):])
    else: p.add_run(text)
    return p

def bullet(doc, text):
    p=doc.add_paragraph(style="List Bullet"); p.add_run(text); p.paragraph_format.space_after=Pt(3); return p

def heading(doc, title, level=1):
    p=doc.add_paragraph(title, style=f"Heading {level}"); p.paragraph_format.space_before=Pt(12); p.paragraph_format.space_after=Pt(6); return p

def main():
    doc=Document(); sec=doc.sections[0]
    sec.top_margin=Cm(2.1); sec.bottom_margin=Cm(2.0); sec.left_margin=Cm(2.3); sec.right_margin=Cm(2.3)
    styles=doc.styles
    styles["Normal"].font.name="Aptos"; styles["Normal"]._element.rPr.rFonts.set(qn("w:ascii"),"Aptos"); styles["Normal"]._element.rPr.rFonts.set(qn("w:hAnsi"),"Aptos"); styles["Normal"].font.size=Pt(10.5)
    for name,size in [("Title",22),("Heading 1",15),("Heading 2",12)]:
        st=styles[name]; st.font.name="Aptos Display" if name=="Title" else "Aptos"; st._element.rPr.rFonts.set(qn("w:ascii"),st.font.name); st._element.rPr.rFonts.set(qn("w:hAnsi"),st.font.name); st.font.size=Pt(size); st.font.color.rgb=RGBColor(0,0,0)
    footer=sec.footer.paragraphs[0]; footer.alignment=WD_ALIGN_PARAGRAPH.CENTER; rr=footer.add_run("AI Powered OCR Document Analysis and Text Extraction System"); rr.font.size=Pt(8); rr.font.color.rgb=RGBColor(90,90,90)

    # Cover
    doc.add_paragraph().paragraph_format.space_after=Pt(42)
    p=doc.add_paragraph(style="Title"); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.add_run("AI Powered OCR Document Analysis and Text Extraction System")
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; r=p.add_run("Machine Learning Project Report"); r.bold=True; r.font.size=Pt(14)
    doc.add_paragraph().paragraph_format.space_after=Pt(26)
    for text in ["Submitted to", "SRM University AP Andhra Pradesh", "for partial fulfillment of the requirements for the award of the degree of", "Bachelor of Science in Computer Science"]:
        p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.add_run(text)
    doc.add_paragraph().paragraph_format.space_after=Pt(20)
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; r=p.add_run("Submitted by"); r.bold=True
    for text in ["MD Arshad Alam  AP24111260003", "Shaik Asif  AP24111260018", "17 November 2026"]:
        p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.add_run(text)
    doc.add_page_break()

    heading(doc,"Abstract")
    para(doc,"This report presents a locally deployable document-analysis application that combines document-image classification, Tesseract optical character recognition, and deterministic text analysis. The system accepts PNG and JPEG uploads, corrects orientation, enhances contrast and sharpness, predicts one of ten document types using a ResNet-50 model, extracts text with local Tesseract OCR, and returns structured JSON and a Streamlit user interface.")
    para(doc,"The final corpus contains 3,482 paired Tobacco-3482 images and QS-OCR text files, split reproducibly into 2,439 training, 521 validation, and 522 held-out test documents. A full ResNet-50 fine-tuning run achieved 73.56% test accuracy, 0.807 weighted precision, 0.736 weighted recall, and 0.750 weighted F1. Macro F1 was 0.733. A confidence threshold of 60% routes uncertain classifications to unknown_needs_review rather than presenting an unreliable category. OCR evaluation tooling is included, but QS-OCR is a Tesseract baseline rather than human ground truth; final CER and WER claims require human-corrected test transcriptions.")
    para(doc,"Keywords: document image classification, optical character recognition, ResNet-50, Tesseract, FastAPI, Streamlit, Tobacco-3482, structured extraction.")

    heading(doc,"Abbreviations")
    table(doc,["Abbreviation","Meaning"],[
        ("AI","Artificial Intelligence"),("API","Application Programming Interface"),("CER","Character Error Rate"),("CNN","Convolutional Neural Network"),("F1","Harmonic mean of precision and recall"),("OCR","Optical Character Recognition"),("QS-OCR","OCR text collection used as a baseline"),("WER","Word Error Rate")],[4,11])

    heading(doc,"1 Introduction")
    heading(doc,"1.1 Background",2)
    para(doc,"Scanned documents are difficult to search, organize, and analyze because both their textual content and document structure are embedded in pixels. OCR makes the text searchable, while document-image classification identifies the probable type of document from visual layout and content cues. Combining both stages supports practical document triage and review.")
    heading(doc,"1.2 Problem Statement",2)
    para(doc,"The project addresses local processing of uploaded document images. The system must validate files, prepare images for analysis, classify document type, extract text without sending the upload to a cloud OCR provider, identify useful fields, and provide a clear route for low-confidence cases.")
    heading(doc,"1.3 Objectives",2)
    for item in ["Create valid local Windows-path image and text manifests for all 3,482 paired records.","Train and evaluate a ResNet-50 classifier for ten Tobacco-3482 document classes.","Integrate preprocessing, classification, local Tesseract OCR, text analysis, JSON output, and a Streamlit interface.","Return document-aware fields, summaries, table candidates, and an explicit review status for low-confidence predictions.","Provide reproducible OCR comparison and human-review tooling without treating QS-OCR text as ground truth."]: bullet(doc,item)
    heading(doc,"1.4 Scope",2)
    para(doc,"The delivered application processes single PNG, JPG, and JPEG images up to 20 MB. PDF ingestion, persistent storage, batch queues, and production monitoring are outside the present implementation. The model is a research prototype and is not intended to make high-impact decisions without human review.")

    heading(doc,"2 Data and Methodology")
    heading(doc,"2.1 Dataset and Pairing",2)
    para(doc,"Tobacco-3482 provides document images across ten categories: advertisement, email, form, letter, memo, news, note, report, resume, and scientific. The companion QS-OCR archive provides matched text files. A manifest-building utility appends rather than replaces identifier suffixes, which correctly handles names such as tob09314.17. Each output record stores absolute Windows paths to its image and baseline text file.")
    table(doc,["Split","Documents","Purpose"],[("Training","2,439","Model fitting"),("Validation","521","Checkpoint selection"),("Test","522","Held-out evaluation"),("Total","3,482","Complete paired corpus")],[3,3,9])
    heading(doc,"2.2 Local Processing Pipeline",2)
    table(doc,["Stage","Operation","Output"],[
        ("Upload validation","Allow PNG, JPG, JPEG and enforce 20 MB limit","Accepted file or stable error"),
        ("Preprocessing","EXIF correction, contrast enhancement, sharpness enhancement","Normalized PNG"),
        ("Classification","ResNet-50 softmax over ten classes","Type, confidence, top predictions"),
        ("OCR","Local Tesseract OCR with word confidences","Extracted text and OCR confidence"),
        ("Text analysis","Patterns, document-aware fields, summaries, table detection","Structured analysis"),
        ("Review routing","Apply 60% type-confidence threshold","unknown_needs_review when uncertain")],[3,5,7])
    heading(doc,"2.3 Classification Model",2)
    para(doc,"The classifier uses torchvision ResNet-50 initialized with ImageNet weights. Training applies randomized crop and small rotation augmentation; inference uses resize, center crop, tensor conversion, and ImageNet normalization. The final fully connected layer is replaced with ten outputs. The model checkpoint and metadata are stored in models/tobacco3482_resnet50.")
    heading(doc,"2.4 OCR and Text Analysis",2)
    para(doc,"Tesseract is called locally through pytesseract using OEM 3 and page-segmentation mode 3. The implementation calculates average word confidence from Tesseract data. It extracts emails, dates, amounts, phone-like values, and word counts, then adds document-aware fields such as resume skills, correspondence subject and recipient, scientific title and abstract indicator, form field candidates, and advertisement headline. Lines separated by tabs, pipes, or wide whitespace are grouped into table candidates.")

    heading(doc,"3 Implementation")
    heading(doc,"3.1 Technology Stack",2)
    table(doc,["Component","Technology","Role"],[
        ("API","FastAPI and Uvicorn","Upload endpoint and JSON response"),
        ("Interface","Streamlit","Image preview, fields, text, and JSON download"),
        ("Model","PyTorch and torchvision","ResNet-50 training and inference"),
        ("OCR","Tesseract and pytesseract","Local text recognition"),
        ("Image processing","Pillow and OpenCV","Normalization and image support"),
        ("Evaluation","scikit-learn and RapidFuzz","Classifier metrics and OCR comparison")],[4,5,6])
    heading(doc,"3.2 API Result Contract",2)
    para(doc,"The analysis response includes source_file, preprocessing operations, page text, processing time, document type, classification confidence, OCR confidence, needs_review, review_reason, key fields, table candidates, and top classification predictions. The Streamlit interface presents the same information and supports JSON download.")
    heading(doc,"3.3 Reliability Controls",2)
    for item in ["Unsupported extensions and mismatched content types are rejected before OCR.","Large uploads above 20 MB receive a 413 response.","A missing model produces an explicit review result instead of an invented label.","Type confidence below 60% and OCR confidence below 45% trigger review guidance.","QS-OCR text is labeled as a baseline and is not used to claim human-verified OCR accuracy."]: bullet(doc,item)

    heading(doc,"4 Results and Discussion")
    heading(doc,"4.1 Classification Evaluation",2)
    para(doc,"The initial three-epoch frozen-backbone transfer-learning run achieved 52.30% test accuracy and 0.352 macro F1. Full fine-tuning improved the held-out 522-document result to 73.56% accuracy and 0.733 macro F1. The final result is substantially stronger, but the error pattern remains uneven and supports retaining the review threshold.")
    table(doc,["Metric","Initial frozen backbone","Final full fine tuning"],[
        ("Test accuracy","52.30%","73.56%"),("Macro precision","0.470","0.790"),("Macro recall","0.390","0.730"),("Macro F1","0.352","0.733"),("Weighted F1","0.455","0.750")],[5,5,5])
    heading(doc,"4.2 Per Class Final Test Metrics",2)
    table(doc,["Class","Precision","Recall","F1","Support"],[
        ("Advertisement","0.970","0.941","0.955","34"),("Email","0.920","0.889","0.904","90"),("Form","0.810","0.785","0.797","65"),("Letter","0.757","0.624","0.684","85"),("Memo","0.922","0.634","0.752","93"),("News","0.929","0.929","0.929","28"),("Note","0.690","0.667","0.678","30"),("Report","0.327","0.925","0.484","40"),("Resume","0.889","0.444","0.593","18"),("Scientific","0.692","0.462","0.554","39")],[4,3,3,3,2])
    heading(doc,"4.3 Interpretation",2)
    para(doc,"Advertisement, email, form, and news perform strongly. Report recall is high but precision is low, showing that the classifier over-predicts reports for some other categories. Resume and scientific recall remain moderate. These outcomes are consistent with a visual-layout classification task in which some document types share similar dense-text structures. The low-confidence routing mechanism is therefore retained in the application.")
    heading(doc,"4.4 OCR Evaluation Status",2)
    para(doc,"The repository includes a 522-document test runner that records per-document OCR latency, local Tesseract output, and comparison text. A stratified human-review queue of 150 documents is also generated. The comparison with QS-OCR is diagnostic only because QS-OCR is itself a Tesseract-era transcription collection. CER and WER must not be claimed as final accuracy until at least 100 to 200 documents have been visually corrected by human reviewers.")

    heading(doc,"5 Testing")
    para(doc,"The completed interface should be tested with a Tobacco-3482 image, a custom image, an invalid file type, a file above the configured size limit, and a visually unusual or low-confidence document. The health endpoint and invalid-file behavior were verified during implementation. End-to-end image tests require a local Tesseract installation discoverable through the standard Windows installation path or the TESSERACT_CMD environment variable.")
    table(doc,["Test case","Expected behavior"],[
        ("Tobacco-3482 image","Classification, local OCR, fields, and JSON output"),("Custom image","Same local processing path with review routing when needed"),("Invalid file type","HTTP 415 with supported-format message"),("Image over 20 MB","HTTP 413 upload-size response"),("Low-confidence image","unknown_needs_review with explanation and top predictions")],[5,10])

    heading(doc,"6 Conclusion")
    para(doc,"The project now delivers a local end-to-end document-analysis workflow rather than an API-dependent prototype. It uses a complete 3,482-document paired corpus, a saved ResNet-50 classifier, local Tesseract OCR, structured text analysis, and a FastAPI plus Streamlit interface. The final held-out classifier result of 73.56% accuracy and 0.733 macro F1 is a meaningful improvement over the initial frozen-backbone baseline. Remaining limitations are class-specific confusion, especially report over-prediction, and the absence of human-verified OCR reference text.")

    heading(doc,"7 Future Work")
    for item in ["Use class-balanced sampling or weighted loss to improve resume, scientific, and report precision.","Tune the confidence threshold using validation calibration rather than a fixed rule alone.","Complete human correction of at least 100 to 200 held-out OCR references and publish CER and WER with confidence intervals.","Add deskewing, denoising, and language detection to image preprocessing.","Add PDF multi-page ingestion, batch processing, persistent storage, and audit logging.","Evaluate generalization on document collections outside Tobacco-3482."]: bullet(doc,item)

    heading(doc,"References")
    for ref in [
        "Tobacco-3482 document image collection.",
        "QS-OCR paired text archive used as an OCR baseline.",
        "PyTorch and torchvision documentation for ResNet-50 training and inference.",
        "Tesseract OCR documentation for local recognition.",
        "FastAPI documentation for Python web APIs.",
        "Streamlit documentation for interactive data applications.",
        "scikit-learn documentation for classification evaluation metrics.",
    ]: doc.add_paragraph(ref, style="List Number")
    doc.core_properties.title="AI Powered OCR Document Analysis and Text Extraction System"
    doc.core_properties.author="MD Arshad Alam and Shaik Asif"
    doc.save(OUT)
    print(OUT.resolve())

if __name__ == "__main__": main()

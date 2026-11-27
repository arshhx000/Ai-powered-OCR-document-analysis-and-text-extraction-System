from pathlib import Path
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

SOURCE = Path("conference_template_working.docx")
OUT = Path("AI_Powered_OCR_Conference_Paper.docx")

def set_columns(section, number):
    sect_pr = section._sectPr
    cols = sect_pr.find(qn("w:cols"))
    if cols is None:
        cols = OxmlElement("w:cols"); sect_pr.append(cols)
    cols.set(qn("w:num"), str(number))
    cols.set(qn("w:space"), "360" if number == 2 else "720")

def clear_body(doc):
    body = doc._element.body
    for child in list(body):
        if child.tag != qn("w:sectPr"): body.remove(child)

def set_text(paragraph, text, bold=False, italic=False, alignment=None):
    paragraph.clear()
    if alignment is not None: paragraph.alignment = alignment
    run = paragraph.add_run(text); run.bold = bold; run.italic = italic
    return paragraph

def p(doc, text="", style="Body Text", bold_lead=None):
    para = doc.add_paragraph(style=style)
    if bold_lead and text.startswith(bold_lead):
        r=para.add_run(bold_lead); r.bold=True; para.add_run(text[len(bold_lead):])
    else: para.add_run(text)
    return para

def h(doc, text, level=1): return doc.add_paragraph(text, style=f"Heading {level}")

def figure_caption(doc, text): return doc.add_paragraph(text, style="figure caption")

def compact_table(doc, rows):
    t=doc.add_table(rows=0, cols=len(rows[0]))
    t.autofit=True
    for ri,row in enumerate(rows):
        cells=t.add_row().cells
        for i,txt in enumerate(row):
            cells[i].text=""
            para=cells[i].paragraphs[0]
            run=para.add_run(txt); run.bold=(ri==0); run.font.size=Pt(7.5)
    return t

def main():
    doc=Document(SOURCE); clear_body(doc)
    # First section is the single-column conference title block.
    set_columns(doc.sections[0], 1)
    title=doc.add_paragraph(style="paper title")
    set_text(title, "AI Powered OCR Document Analysis and Text Extraction System", alignment=WD_ALIGN_PARAGRAPH.CENTER)
    author1=doc.add_paragraph(style="Author")
    set_text(author1, "MD Arshad Alam\nDepartment of Computer Science\nSRM University AP, Andhra Pradesh, India", alignment=WD_ALIGN_PARAGRAPH.CENTER)
    author2=doc.add_paragraph(style="Author")
    set_text(author2, "Shaik Asif\nDepartment of Computer Science\nSRM University AP, Andhra Pradesh, India", alignment=WD_ALIGN_PARAGRAPH.CENTER)
    abstract=doc.add_paragraph(style="Abstract")
    set_text(abstract, "Abstract—This paper presents a local document-analysis system that combines ResNet-50 document image classification, Tesseract optical character recognition, and deterministic text analysis. The implementation processes PNG and JPEG uploads through image normalization, type prediction, local OCR, field extraction, table-candidate detection, and JSON presentation in FastAPI and Streamlit. The complete paired corpus contains 3,482 Tobacco-3482 images and corresponding QS-OCR text files. A reproducible 2,439/521/522 train/validation/test split was used. Full ResNet-50 fine-tuning attained 73.56% held-out test accuracy and 0.733 macro F1 across ten document types. A 60% confidence threshold returns unknown_needs_review for uncertain predictions. QS-OCR is treated as an OCR baseline rather than human ground truth; therefore, final CER and WER claims remain pending human correction of test transcriptions.")
    keywords=doc.add_paragraph(style="Keywords")
    set_text(keywords, "Keywords—document image classification, optical character recognition, ResNet-50, Tesseract, FastAPI, Streamlit, Tobacco-3482")
    body=doc.add_section(WD_SECTION.CONTINUOUS); set_columns(body,2)

    h(doc,"I. INTRODUCTION")
    p(doc,"Document images such as letters, forms, reports, and scientific publications contain both layout information and textual content. Automatic processing therefore benefits from two complementary tasks: document image classification identifies the type of page, while optical character recognition (OCR) converts visible text into searchable content. This work integrates both tasks in a local application intended for image-based document analysis.")
    p(doc,"The system was designed to avoid sending uploaded documents to a hosted OCR service. An image upload is validated, normalized, classified by a fine-tuned ResNet-50 model, recognized by local Tesseract OCR, and analyzed into structured fields. ResNet architectures support optimization of deep visual classifiers through residual learning [2], while Tesseract provides an established open-source OCR engine [3].")
    p(doc,"The principal contributions are: (1) rebuilding valid Windows-path manifests for all locally available image/text pairs; (2) training and evaluating a local ten-class classifier; (3) integrating local OCR and confidence-aware text analysis into FastAPI and Streamlit; and (4) providing a reproducible evaluation path that separates OCR baseline comparison from human-verified OCR accuracy.")

    h(doc,"II. DATASET AND PROBLEM FORMULATION")
    p(doc,"The data combine the Tobacco-3482 document image collection with QS-OCR text files. Tobacco-3482 is a commonly used small document-image benchmark with diverse layouts and document classes [1]. The local corpus contains ten categories: advertisement, email, form, letter, memo, news, note, report, resume, and scientific. Each retained record includes an image path, a matching text-file path, the class label, and baseline text.")
    compact_table(doc, [["Split","Count","Role"],["Train","2,439","Model fitting"],["Validation","521","Checkpoint selection"],["Test","522","Held-out evaluation"],["Total","3,482","Paired corpus"]])
    figure_caption(doc,"TABLE I. Local paired corpus split")
    p(doc,"The classifier maps a document image x to one of ten labels y. Its softmax confidence is used for routing rather than as proof of correctness. When the highest class probability is below 0.60, the application emits unknown_needs_review. This choice preserves a review path for ambiguous layouts, which is important because visually similar reports, letters, memos, and scientific pages may share dense textual structure.")

    h(doc,"III. METHODOLOGY")
    h(doc,"A. Image Preparation and Classification",2)
    p(doc,"For production inference, the system corrects EXIF orientation, converts the upload to RGB, enhances contrast and sharpness, and writes a normalized PNG. ResNet-50 inference uses resize, center crop, tensor conversion, and ImageNet normalization. Training uses randomized crops and small rotations, and the final fully connected layer is replaced with a ten-output classifier. The trained checkpoint and model metadata are stored locally in models/tobacco3482_resnet50.")
    h(doc,"B. Local OCR and Text Analysis",2)
    p(doc,"Tesseract is invoked through pytesseract with OEM 3 and page segmentation mode 3. The program returns text as well as word-level confidence values, from which the implementation calculates an average OCR confidence. The text-analysis stage extracts emails, dates, amounts, phone-like values, and word count. It then applies document-aware rules, including candidate skills for resumes, subject/recipient lines for correspondence, scientific title and abstract indicators, form-field candidates, and advertising headlines.")
    h(doc,"C. Tables and Review Routing",2)
    p(doc,"Potential tables are detected from lines separated by tabs, pipe characters, or wide whitespace and are returned as structured row candidates. The final response contains preprocessing evidence, page text, predicted type, classification confidence, OCR confidence, top predictions, a summary, fields, tables, processing time, and review guidance. This architecture makes every decision visible to the user interface and JSON consumer.")

    h(doc,"IV. IMPLEMENTATION")
    p(doc,"The implementation uses Python, PyTorch, torchvision, Pillow, OpenCV, pytesseract, FastAPI, Uvicorn, Streamlit, scikit-learn, and RapidFuzz. FastAPI exposes a multipart upload endpoint and returns typed JSON; Streamlit presents image preview, confidence, review status, structured fields, page text, and downloadable JSON. Unsupported formats are rejected with HTTP 415 and images larger than 20 MB receive HTTP 413.")
    p(doc,"The processing order is: image upload, validation, preprocessing, ResNet-50 type prediction, local Tesseract OCR, text analysis, and JSON/UI output. A classifier model missing from disk does not produce a fabricated class; instead, the system returns an explicit review result. This behavior supports safer interactive testing and makes deployment failures understandable.")

    h(doc,"V. EXPERIMENTS AND RESULTS")
    p(doc,"An initial three-epoch frozen-backbone transfer-learning run achieved 52.30% accuracy and 0.352 macro F1. Full fine-tuning improved test accuracy to 73.56%, weighted F1 to 0.750, and macro F1 to 0.733 on the 522-image held-out set. The result demonstrates that adapting the full backbone materially improves the local classifier beyond the initial prototype.")
    compact_table(doc, [["Measure","Frozen backbone","Full fine tuning"],["Accuracy","52.30%","73.56%"],["Macro precision","0.470","0.790"],["Macro recall","0.390","0.730"],["Macro F1","0.352","0.733"],["Weighted F1","0.455","0.750"]])
    figure_caption(doc,"TABLE II. Held-out classifier evaluation")
    p(doc,"Class-level performance was strongest for advertisement (F1 0.955), email (0.904), form (0.797), memo (0.752), and news (0.929). The model obtained high report recall (0.925) but low report precision (0.327), indicating over-prediction of the report class. Resume and scientific recall were 0.444 and 0.462 respectively. These class-specific differences justify keeping the confidence threshold and review state active in the application.")
    p(doc,"A confusion matrix generated from all held-out predictions confirms the main error pattern: letters, memos, resumes, and scientific documents are frequently assigned to report. This is plausible because these categories can share similar page layouts and text density. Future versions should investigate class-balanced loss, calibrated confidence, and multimodal text-layout features to reduce this confusion.")

    h(doc,"VI. OCR EVALUATION BOUNDARY")
    p(doc,"The project includes a runner that processes all 522 test images, records per-document OCR latency, and compares output with QS-OCR text. However, QS-OCR is itself an OCR baseline rather than a human transcription. Consequently, any CER or WER produced directly against QS-OCR is only a comparison between OCR outputs and must not be represented as final recognition accuracy. A stratified queue of 150 test documents has been prepared for visual human correction; final OCR claims should be reported only after at least 100 to 200 corrected reference texts are available.")

    h(doc,"VII. CONCLUSION")
    p(doc,"This work delivers a local end-to-end document-analysis application built around a complete 3,482-document paired corpus. The final ResNet-50 classifier reached 73.56% held-out accuracy and 0.733 macro F1, a large improvement over the initial frozen-backbone baseline. The application couples this classifier with local Tesseract OCR, field extraction, table-candidate detection, confidence reporting, and an explicit unknown_needs_review state. The system is appropriate for functional testing and document triage; production deployment should follow further class-balancing, confidence calibration, and human-verified OCR evaluation.")

    h(doc,"REFERENCES")
    refs=[
        "[1] Tobacco-3482 document image collection and local QS-OCR paired-text archive, accessed for this project in 2026.",
        "[2] K. He, X. Zhang, S. Ren, and J. Sun, “Deep residual learning for image recognition,” in Proc. IEEE CVPR, 2016, pp. 770–778, doi: 10.1109/CVPR.2016.90.",
        "[3] R. Smith, “An overview of the Tesseract OCR engine,” in Proc. Ninth ICDAR, 2007, pp. 629–633, doi: 10.1109/ICDAR.2007.4376991.",
        "[4] PyTorch Contributors, “PyTorch documentation,” 2026. [Online]. Available: https://pytorch.org/docs/.",
        "[5] FastAPI Contributors, “FastAPI documentation,” 2026. [Online]. Available: https://fastapi.tiangolo.com/.",
        "[6] Streamlit Inc., “Streamlit documentation,” 2026. [Online]. Available: https://docs.streamlit.io/.",
        "[7] Scikit-learn Developers, “Classification metrics,” 2026. [Online]. Available: https://scikit-learn.org/stable/modules/model_evaluation.html."
    ]
    for ref in refs: doc.add_paragraph(ref, style="references")
    doc.core_properties.title="AI Powered OCR Document Analysis and Text Extraction System"
    doc.core_properties.author="MD Arshad Alam; Shaik Asif"
    doc.save(OUT)
    print(OUT.resolve())

if __name__ == "__main__": main()

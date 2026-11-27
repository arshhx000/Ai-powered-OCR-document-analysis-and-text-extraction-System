"""Create a detailed Word report for the AI-powered OCR project.

This builder intentionally uses only Python's standard library so it can run
even before the project's OCR dependencies have been installed.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path
from xml.sax.saxutils import escape
from zipfile import ZIP_DEFLATED, ZipFile


OUTPUT = Path("Project_Report_AI_Powered_OCR_System.docx")

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"


def run(text: str, *, bold: bool = False, size: int | None = None, color: str | None = None) -> str:
    """Return one escaped WordprocessingML run."""
    props = []
    if bold:
        props.append("<w:b/>")
    if size:
        props.append(f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/>')
    if color:
        props.append(f'<w:color w:val="{color}"/>')
    preserve = ' xml:space="preserve"' if text.startswith(" ") or text.endswith(" ") else ""
    return f'<w:r><w:rPr>{"".join(props)}</w:rPr><w:t{preserve}>{escape(text)}</w:t></w:r>'


def paragraph(
    text: str = "",
    *,
    style: str | None = None,
    bold: bool = False,
    size: int | None = None,
    color: str | None = None,
    align: str | None = None,
    spacing_before: int = 0,
    spacing_after: int = 120,
    page_break_before: bool = False,
    keep_next: bool = False,
) -> str:
    """Return a paragraph with a single text run and controlled spacing."""
    props = []
    if style:
        props.append(f'<w:pStyle w:val="{style}"/>')
    if align:
        props.append(f'<w:jc w:val="{align}"/>')
    props.append(f'<w:spacing w:before="{spacing_before}" w:after="{spacing_after}" w:line="276" w:lineRule="auto"/>')
    if page_break_before:
        props.append("<w:pageBreakBefore/>")
    if keep_next:
        props.append("<w:keepNext/>")
    return f'<w:p><w:pPr>{"".join(props)}</w:pPr>{run(text, bold=bold, size=size, color=color)}</w:p>'


def rich_paragraph(parts: list[tuple[str, bool]], *, spacing_after: int = 120) -> str:
    """Return a paragraph composed of plain and bold spans."""
    runs = "".join(run(text, bold=bold) for text, bold in parts)
    return f'<w:p><w:pPr><w:spacing w:after="{spacing_after}" w:line="276" w:lineRule="auto"/></w:pPr>{runs}</w:p>'


def bullet(text: str) -> str:
    """Return a hanging-indent bullet paragraph."""
    return (
        '<w:p><w:pPr><w:ind w:left="540" w:hanging="270"/>'
        '<w:spacing w:after="72" w:line="276" w:lineRule="auto"/></w:pPr>'
        f'{run("• ", bold=True, color="17365D")}{run(text)}</w:p>'
    )


def page_break() -> str:
    """Return a page-break paragraph."""
    return '<w:p><w:r><w:br w:type="page"/></w:r></w:p>'


def table(headers: list[str], rows: list[list[str]], widths: list[int]) -> str:
    """Build a compact fixed-layout table with navy header and light borders."""
    grid = "".join(f'<w:gridCol w:w="{width}"/>' for width in widths)
    def cell(text: str, width: int, *, header: bool = False) -> str:
        shade = '<w:shd w:fill="17365D"/>' if header else ''
        text_color = 'FFFFFF' if header else '000000'
        return (
            f'<w:tc><w:tcPr><w:tcW w:w="{width}" w:type="dxa"/>{shade}'
            '<w:tcMar><w:top w:w="90" w:type="dxa"/><w:left w:w="110" w:type="dxa"/>'
            '<w:bottom w:w="90" w:type="dxa"/><w:right w:w="110" w:type="dxa"/></w:tcMar>'
            '<w:vAlign w:val="center"/></w:tcPr>'
            f'<w:p><w:pPr><w:spacing w:after="0" w:line="240" w:lineRule="auto"/></w:pPr>{run(text, bold=header, color=text_color)}</w:p></w:tc>'
        )
    header = '<w:tr>' + ''.join(cell(text, widths[i], header=True) for i, text in enumerate(headers)) + '</w:tr>'
    body = ''.join('<w:tr>' + ''.join(cell(text, widths[i]) for i, text in enumerate(row)) + '</w:tr>' for row in rows)
    borders = ''.join(f'<w:{edge} w:val="single" w:sz="6" w:color="D9E2F3"/>' for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'))
    return (
        '<w:tbl><w:tblPr><w:tblW w:w="0" w:type="auto"/><w:tblLayout w:type="fixed"/>'
        f'<w:tblBorders>{borders}</w:tblBorders></w:tblPr><w:tblGrid>{grid}</w:tblGrid>{header}{body}</w:tbl>'
    )


def build_document() -> str:
    """Compose a clear, detailed project report based on the audited workspace."""
    body: list[str] = []
    body += [
        paragraph("AI Powered OCR Document Analysis and Text Extraction System", style="Title", size=34, color="000000", spacing_before=1800, spacing_after=260, align="center"),
        paragraph("Detailed Project Report", size=20, color="17365D", spacing_after=300, align="center"),
        paragraph("Project status, dataset validation, implementation review, evaluation findings, and next steps", size=22, color="4F4F4F", spacing_after=900, align="center"),
        paragraph(f"Prepared on {date.today().strftime('%B %d, %Y')}", size=20, color="4F4F4F", spacing_after=120, align="center"),
        paragraph("Prepared for the AI Powered OCR Document Analysis and Text Extraction System project", size=18, color="4F4F4F", spacing_after=0, align="center"),
        page_break(),
        paragraph("Executive Summary", style="Heading1", size=28, color="000000", spacing_after=180, keep_next=True),
        paragraph(
            "This project is an intelligent document-processing prototype that accepts scanned document images or PDFs, improves image quality, extracts readable text, identifies the document category, and returns an analysis result in structured JSON. The intended workflow is input validation, preprocessing, document classification, optical character recognition, text analysis, and export of usable results.",
        ),
        paragraph(
            "The project uses the Tobacco-3482 document-image collection together with associated QS-OCR text and manifest files. The full source collections contain 3,482 images and 3,482 text files across ten document categories. The final paired working dataset used for model development contains 1,530 training records, 325 validation records and 325 test records.",
        ),
        paragraph(
            "The prototype demonstrates a local Tesseract OCR stage and a ResNet-50 document classifier trained for three epochs in Google Colab. The reported test accuracy is 0.7823. Its weighted precision is 0.3168, weighted recall is 0.4523 and weighted F1-score is 0.3473. The classifier is therefore a working prototype, but further work is needed to improve classification quality and calibrate confidence before automatic decisions are trusted.",
        ),
        paragraph("Project Objective", style="Heading1", size=28, color="000000", spacing_before=240, spacing_after=180, keep_next=True),
        paragraph(
            "The goal is to build an AI-powered OCR application that transforms document images into searchable text and document-aware information. It should accept common image or PDF inputs, identify the most likely document class, extract text locally or through an OCR provider, detect useful values such as emails, dates and currency amounts, and return both the extracted text and analysis metadata in a clear user interface and API response.",
        ),
        paragraph("Target Processing Flow", style="Heading2", size=24, color="17365D", spacing_before=180, spacing_after=120, keep_next=True),
        bullet("Input: a user uploads a JPG, JPEG, PNG, or PDF document."),
        bullet("Validation: the service checks file extension, media type, and upload size."),
        bullet("Preprocessing: image orientation is corrected and contrast and sharpness can be enhanced."),
        bullet("Classification: a vision model predicts one of the supported document types."),
        bullet("OCR: Tesseract LSTM extracts text locally; the API design can alternatively use Mistral OCR."),
        bullet("Analysis: text is summarized and scanned for useful entities such as emails, dates, amounts, and tables."),
        bullet("Output: the application returns page-level text, document type, confidence, extracted fields, tables, and processing time."),
        page_break(),
        paragraph("System Architecture", style="Heading1", size=28, color="000000", spacing_after=180, keep_next=True),
        paragraph("The project has two complementary implementation paths. The application source is organized around a FastAPI backend and Streamlit user interface. The Google Colab prototype uses a local image classifier and Tesseract OCR to avoid a paid API requirement during experimentation."),
        table(
            ["Layer", "Current implementation", "Purpose"],
            [
                ["User interface", "Streamlit dashboard", "Upload documents, view extracted text and download JSON."],
                ["API", "FastAPI", "Expose health check and document-analysis endpoints."],
                ["Preprocessing", "Pillow image operations", "Correct EXIF orientation and lightly improve contrast and sharpness."],
                ["Classification", "ResNet-50 fine-tuning in Colab", "Classify documents into the project taxonomy."],
                ["OCR", "Tesseract LSTM local OCR", "Extract text without an external paid service."],
                ["Optional hosted OCR", "Mistral OCR and constrained chat parsing", "Provide page layout OCR and structured fields when an API key is configured."],
                ["Evaluation", "RapidFuzz Levenshtein metrics", "Measure text similarity, latency and classification performance."],
            ],
            [1500, 2450, 3250],
        ),
        paragraph("Core Project Files", style="Heading2", size=24, color="17365D", spacing_before=240, spacing_after=120, keep_next=True),
        table(
            ["File", "Role", "Audit status"],
            [
                ["app.py", "FastAPI API and upload lifecycle", "Source compiles."],
                ["core.py", "OCR provider access, preprocessing, classification prompt and result assembly", "Source compiles."],
                ["schemas.py", "Typed response contracts", "Source compiles."],
                ["streamlit_app.py", "User-facing dashboard", "Source compiles."],
                ["evaluate.py", "CER, WER, token F1, exact match and latency evaluator", "Source compiles; dependency must be installed."],
                ["prepare_qs_ocr.py", "Creates reproducible split manifests", "Source compiles."],
                ["requirements.txt", "Application dependencies", "Valid specification; packages are not installed locally."],
            ],
            [1650, 3800, 1750],
        ),
        page_break(),
        paragraph("Dataset Inventory and Validation", style="Heading1", size=28, color="000000", spacing_after=180, keep_next=True),
        paragraph("Two related datasets support this project. Tobacco-3482 provides source images and category labels. QS-OCR-small provides text produced previously by Tesseract for corresponding documents. QS-OCR text is useful as a baseline comparison, but it is not manually verified ground truth and must not be treated as a final OCR truth source."),
        table(
            ["Dataset", "Contents", "Verified count", "Use in project"],
            [
                ["Tobacco-3482", "Scanned document images", "3,482 images", "Classifier training, OCR input, visual document analysis."],
                ["QS-OCR-small", "Text files grouped by document type", "3,482 text files", "Baseline OCR comparison and category-aligned text reference."],
                ["Official source manifests", "JSONL records with ID, label and reference text", "2,439 train; 521 validation; 522 test", "Original class-stratified source split."],
                ["Final paired manifests", "Image and matching text paths", "1,530 train; 325 validation; 325 test", "Working split used for the Colab classifier experiment."],
            ],
            [1550, 2450, 1450, 2750],
        ),
        paragraph("Class Distribution", style="Heading2", size=24, color="17365D", spacing_before=240, spacing_after=120, keep_next=True),
        table(
            ["Document category", "Count", "Training", "Validation", "Test"],
            [
                ["Advertisement", "230", "161", "35", "34"],
                ["Email", "599", "419", "90", "90"],
                ["Form", "431", "302", "64", "65"],
                ["Letter", "567", "397", "85", "85"],
                ["Memo", "620", "434", "93", "93"],
                ["News", "188", "132", "28", "28"],
                ["Note", "201", "141", "30", "30"],
                ["Report", "265", "186", "39", "40"],
                ["Resume", "120", "84", "18", "18"],
                ["Scientific", "261", "183", "39", "39"],
                ["Total", "3,482", "2,439", "521", "522"],
            ],
            [2700, 1050, 1350, 1350, 1350],
        ),
        paragraph("Pairing Result", style="Heading2", size=24, color="17365D", spacing_before=240, spacing_after=120, keep_next=True),
        paragraph("The workspace audit confirmed 3,482 image identifiers, 3,482 text identifiers, and 3,482 exact intersections. There are no images without matching QS-OCR text and no QS-OCR text files without matching images. This is the required foundation for reproducible OCR-baseline comparisons."),
        paragraph("Important Data Limitation", style="Heading2", size=24, color="17365D", spacing_before=180, spacing_after=120, keep_next=True),
        paragraph("The QS-OCR corpus was generated by Tesseract. Therefore, a CER or WER calculation against QS-OCR measures agreement with an earlier Tesseract output, not definitive character recognition correctness. For a final academic or deployment-quality OCR result, create a manually corrected held-out set of at least 100 to 200 pages and use it as the true test reference."),
        page_break(),
        paragraph("Implementation Progress", style="Heading1", size=28, color="000000", spacing_after=180, keep_next=True),
        table(
            ["Capability", "Current status", "Evidence and implication"],
            [
                ["Dataset acquisition", "Complete", "Both source images and QS-OCR texts are locally present and fully paired."],
                ["Split generation", "Complete", "Train, validation and test JSONL manifests are valid and class-stratified."],
                ["Image preprocessing", "Implemented", "Pillow-based orientation correction, contrast and sharpness logic exists in the API design; Colab prototype includes OCR-oriented enhancement."],
                ["Local OCR", "Prototype working", "Tesseract LSTM extracted readable text from sample images."],
                ["Document classification", "Prototype trained", "ResNet-50 was trained for three epochs on the paired working dataset. It requires further improvement and confidence calibration."],
                ["Text analysis", "Basic prototype", "Character count, word count, email, date and amount detection were demonstrated."],
                ["API and UI", "Source prepared", "FastAPI and Streamlit source compiles, but local dependencies were not installed during the audit."],
                ["Classifier evaluation", "Prototype result available", "Reported test accuracy is 0.7823; weighted precision, recall and F1 are 0.3168, 0.4523 and 0.3473."],
            ],
            [1800, 1800, 4600],
        ),
        paragraph("Current Results", style="Heading2", size=24, color="17365D", spacing_before=240, spacing_after=120, keep_next=True),
        paragraph("The ResNet-50 classifier was trained for three epochs and evaluated on the paired test split. The local OCR stage converts a document to grayscale, applies contrast enhancement, enlarges smaller images, and then runs Tesseract. The final analysis function combines the predicted document type, classification confidence, extracted text, OCR engine and processing time into a structured result."),
        table(
            ["Metric", "Reported value", "Interpretation"],
            [
                ["Training duration", "3 epochs", "ResNet-50 was fine-tuned on the final paired working dataset."],
                ["Test accuracy", "0.7823", "The classifier correctly predicted the category for approximately 78.23 percent of test examples."],
                ["Weighted precision", "0.3168", "Requires improvement; evaluate with per-class scores to identify weak categories."],
                ["Weighted recall", "0.4523", "Indicates that several categories are still missed or confused."],
                ["Weighted F1-score", "0.3473", "Shows a need for improved class balance, training quality and confidence calibration."],
                ["OCR preprocessing", "Grayscale, contrast enhancement and enlargement", "Improves image legibility before local Tesseract OCR."],
                ["OCR output", "Structured result", "Includes extracted text, OCR engine, processing time, predicted type and confidence."],
            ],
            [1850, 1850, 4500],
        ),
        paragraph("Interpretation of the Classifier Metrics", style="Heading2", size=24, color="17365D", spacing_before=240, spacing_after=120, keep_next=True),
        paragraph("The reported test accuracy demonstrates that the classifier can make useful document-type predictions, but the lower weighted precision, recall and F1-score show that performance is not consistent across all classes. The finished system should implement a confidence threshold. When the maximum class probability is below that threshold, it should return unknown_needs_review alongside the raw prediction instead of presenting an uncertain class as certain."),
        page_break(),
        paragraph("Issues Requiring Correction", style="Heading1", size=28, color="000000", spacing_after=180, keep_next=True),
        table(
            ["Issue", "Why it matters", "Required correction"],
            [
                ["Stale paired manifests", "Earlier paired JSONL files reference Google Colab paths that do not exist on Windows.", "Regenerate paired manifests with local image_path and baseline_text_path values. Validate every path before replacing existing files."],
                ["Duplicate folder cleanup", "Nested manifest and results directories previously caused code to miss files.", "Keep only one direct set of train, validation and test files in each manifest directory."],
                ["No local virtual environment", "The workspace audit found FastAPI, Pillow, Streamlit, Mistral SDK and RapidFuzz unavailable in local Python.", "Create a virtual environment and install requirements plus local OCR packages."],
                ["No saved model", "The local workspace does not contain the Colab-trained model directory.", "Export the trained ResNet-50 model, image processor and label map from Colab into the project models directory."],
                ["Invalid notebook export", "The file ai_powered_ocr_document_analysis_and_text_extraction_system.py contains Colab ! commands and is not valid Python.", "Retain the notebook as .ipynb, or refactor it into valid importable Python modules."],
                ["Inadequate ground truth", "QS-OCR is prior OCR output, not human transcription.", "Build a manually corrected held-out reference set for final OCR accuracy claims."],
            ],
            [1900, 3150, 3150],
        ),
        paragraph("Recommended Completion Plan", style="Heading1", size=28, color="000000", spacing_before=240, spacing_after=180, keep_next=True),
        table(
            ["Phase", "Action", "Acceptance criterion"],
            [
                ["1", "Rebuild paired manifests", "All 3,482 records resolve to valid local image and text paths."],
                ["2", "Prepare runtime", "Virtual environment installs application, OCR, machine-learning and evaluation packages without errors."],
                ["3", "Improve classifier", "Tune ResNet-50 or a comparable model on the paired training split and select a checkpoint using validation weighted F1."],
                ["4", "Evaluate classifier", "Publish per-class precision, recall and F1 alongside the current 0.7823 test accuracy; analyze common confusions."],
                ["5", "Integrate local pipeline", "FastAPI/Streamlit accepts a user image, performs local classification plus Tesseract OCR, and returns JSON."],
                ["6", "Add document-aware analysis", "Return a concise summary and class-sensitive extracted fields; use low-confidence review handling."],
                ["7", "Final OCR evaluation", "Run the full 522-page test split and a manually corrected subset; report latency and limitations honestly."],
                ["8", "End-to-end testing", "Verify valid image, invalid file, large image, custom image and low-confidence scenarios."],
            ],
            [750, 3550, 3900],
        ),
        page_break(),
        paragraph("Recommended Final Output Contract", style="Heading1", size=28, color="000000", spacing_after=180, keep_next=True),
        paragraph("A completed request should return a result that clearly distinguishes observed OCR evidence from AI interpretation. The OCR text is auditable evidence; document type, summary and extracted fields are model interpretations and should include confidence or review status where appropriate."),
        table(
            ["Field", "Meaning"],
            [
                ["source_file", "Original uploaded filename."],
                ["document_type", "Accepted predicted category or unknown_needs_review."],
                ["raw_predicted_type", "Highest-scoring class before thresholding."],
                ["classification_confidence", "Probability or calibrated confidence associated with the predicted class."],
                ["preprocessing", "Orientation and image-improvement operations applied."],
                ["ocr_text", "Extracted plain text for the uploaded page."],
                ["analysis", "Summary, detected emails, dates, amounts, tables and class-specific fields."],
                ["processing_ms", "End-to-end latency per page."],
                ["review_required", "True when confidence is too low or required fields fail validation."],
            ],
            [2600, 5600],
        ),
        paragraph("Conclusion", style="Heading1", size=28, color="000000", spacing_before=240, spacing_after=180, keep_next=True),
        paragraph("The project has a strong and now fully paired dataset foundation. Its local OCR capability has been demonstrated and the application source is organized for API and dashboard use. The main gap is not data availability: it is the quality and integration of the classifier, the regeneration of local path manifests, and final evaluation against an appropriate human-corrected reference. Once these tasks are completed, the project can be presented accurately as an AI Powered OCR Document Analysis and Text Extraction System."),
        rich_paragraph([("Keywords: ", True), ("OCR, document analysis, ResNet-50, document classification, Tesseract, deep learning, image processing.", False)], spacing_after=180),
        paragraph("Appendix A  Dataset Audit Evidence", style="Heading1", size=28, color="000000", spacing_before=240, spacing_after=180, keep_next=True),
        bullet("Tobacco-3482: 3,482 image files across 10 classes."),
        bullet("QS-OCR-small: 3,482 text files across the same 10 classes."),
        bullet("Exact image-to-text identifier intersection: 3,482."),
        bullet("Images without text: 0. Text records without image: 0."),
        bullet("Original split JSONL files: valid JSON with zero parse errors."),
        bullet("Application source compilation: passed for app.py, core.py, schemas.py, evaluate.py, prepare_qs_ocr.py and streamlit_app.py."),
    ]

    sect = (
        '<w:sectPr><w:pgSz w:w="12240" w:h="15840"/>'
        '<w:pgMar w:top="1080" w:right="1080" w:bottom="1080" w:left="1080" w:header="720" w:footer="720" w:gutter="0"/>'
        '</w:sectPr>'
    )
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<w:document xmlns:w="{W_NS}" xmlns:r="{R_NS}"><w:body>{"".join(body)}{sect}</w:body></w:document>'
    )


def build_styles() -> str:
    """Define clean styles for title and headings."""
    return f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="{W_NS}">
  <w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Aptos" w:hAnsi="Aptos"/><w:sz w:val="22"/></w:rPr></w:rPrDefault></w:docDefaults>
  <w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/><w:pPr><w:spacing w:after="120" w:line="276" w:lineRule="auto"/></w:pPr><w:rPr><w:rFonts w:ascii="Aptos" w:hAnsi="Aptos"/><w:sz w:val="22"/></w:rPr></w:style>
  <w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:qFormat/><w:rPr><w:rFonts w:ascii="Aptos Display" w:hAnsi="Aptos Display"/><w:b/><w:color w:val="000000"/><w:sz w:val="34"/></w:rPr></w:style>
  <w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:spacing w:before="260" w:after="130"/></w:pPr><w:rPr><w:b/><w:color w:val="000000"/><w:sz w:val="28"/></w:rPr></w:style>
  <w:style w:type="paragraph" w:styleId="Heading2"><w:name w:val="heading 2"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:spacing w:before="220" w:after="110"/></w:pPr><w:rPr><w:b/><w:color w:val="17365D"/><w:sz w:val="24"/></w:rPr></w:style>
</w:styles>'''


def build_content_types() -> str:
    return '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
  <Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>
  <Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>
</Types>'''


def write_docx() -> None:
    """Package the OOXML parts into a valid DOCX archive."""
    package_rels = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
 <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
 <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>
 <Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>
</Relationships>'''
    document_rels = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
 <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>'''
    core = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"><dc:title>AI Powered OCR Document Analysis and Text Extraction System</dc:title><dc:subject>Detailed Project Report</dc:subject><dc:creator>Project Team</dc:creator><cp:lastModifiedBy>Project Team</cp:lastModifiedBy><dcterms:created xsi:type="dcterms:W3CDTF">{date.today().isoformat()}T00:00:00Z</dcterms:created></cp:coreProperties>'''
    app = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties" xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes"><Application>Microsoft Word</Application></Properties>'''
    with ZipFile(OUTPUT, "w", ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", build_content_types())
        archive.writestr("_rels/.rels", package_rels)
        archive.writestr("word/document.xml", build_document())
        archive.writestr("word/styles.xml", build_styles())
        archive.writestr("word/_rels/document.xml.rels", document_rels)
        archive.writestr("docProps/core.xml", core)
        archive.writestr("docProps/app.xml", app)
    print(f"Created {OUTPUT.resolve()}")


if __name__ == "__main__":
    write_docx()

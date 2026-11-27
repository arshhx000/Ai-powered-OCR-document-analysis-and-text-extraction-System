from pathlib import Path
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches

SOURCE = Path("AI_Powered_OCR_Conference_Paper.docx")
OUT = Path("AI_Powered_OCR_Conference_Paper_With_Visuals.docx")
VISUALS = Path("public/ml_concepts")

def columns(section, count):
    cols = section._sectPr.find(qn("w:cols"))
    if cols is None:
        cols = OxmlElement("w:cols"); section._sectPr.append(cols)
    cols.set(qn("w:num"), str(count)); cols.set(qn("w:space"), "360" if count == 2 else "720")

def heading(doc, text):
    return doc.add_paragraph(text, style="Heading 1")

def figure(doc, path, caption, width):
    paragraph = doc.add_paragraph(); paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.add_run().add_picture(str(path), width=Inches(width))
    cap = doc.add_paragraph(caption, style="figure caption"); cap.alignment = WD_ALIGN_PARAGRAPH.CENTER

def main():
    doc = Document(SOURCE)
    # A full-width page keeps the dense matrix readable.
    one = doc.add_section(WD_SECTION.NEW_PAGE); columns(one, 1)
    heading(doc, "APPENDIX A. HELD OUT TEST CONFUSION MATRIX")
    p = doc.add_paragraph(style="Body Text")
    p.add_run("Figure A1 presents the actual confusion matrix calculated from all 522 held-out test documents. Rows indicate actual classes and columns indicate predictions. The report class receives a number of false-positive predictions, consistent with its lower precision discussed in Section V.")
    figure(doc, Path("public/results_confusion_matrix.png"), "Fig. A1. Confusion matrix for the final ResNet-50 classifier on the 522-document held-out test set.", 6.65)
    # Two-column appendix preserves the conference-paper body convention.
    two = doc.add_section(WD_SECTION.NEW_PAGE); columns(two, 2)
    heading(doc, "APPENDIX B. MACHINE LEARNING CONCEPT VISUALS")
    p = doc.add_paragraph(style="Body Text")
    p.add_run("The following figures are explanatory machine-learning concepts prepared for the report. They are not experimental outputs of the ResNet-50 document-classification system and must not be interpreted as project-result plots.")
    figures = [
        ("01_simple_linear_regression.png", "Fig. B1. Simple linear regression concept."),
        ("02_multiple_linear_regression.png", "Fig. B2. Multiple linear regression concept."),
        ("03_polynomial_regression.png", "Fig. B3. Polynomial regression concept."),
        ("04_residual_plot.png", "Fig. B4. Residual-plot concept."),
        ("05_actual_vs_predicted.png", "Fig. B5. Actual-versus-predicted diagnostic concept."),
        ("06_decision_tree.png", "Fig. B6. Decision-tree classification concept."),
        ("07_knn_distance.png", "Fig. B7. K-nearest-neighbors distance concept."),
        ("08_pca.png", "Fig. B8. Principal-component-analysis concept."),
        ("09_svm_margin.png", "Fig. B9. Support-vector-machine margin concept."),
        ("10_ann_layers.png", "Fig. B10. Artificial-neural-network layer concept."),
    ]
    for name, caption in figures:
        figure(doc, VISUALS / name, caption, 2.78)
    doc.core_properties.title = "AI Powered OCR Document Analysis and Text Extraction System"
    doc.save(OUT)
    print(OUT.resolve())

if __name__ == "__main__": main()

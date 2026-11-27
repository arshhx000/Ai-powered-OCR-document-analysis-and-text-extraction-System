from pathlib import Path
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches

SOURCE = Path("AI_Powered_OCR_Project_Report_Updated.docx")
OUT = Path("AI_Powered_OCR_Project_Report_With_Visuals.docx")
VISUALS = Path("public/ml_concepts")

def picture(doc, path, caption, width):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(path), width=Inches(width))
    cap = doc.add_paragraph(caption); cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in cap.runs: run.italic = True

def main():
    doc = Document(SOURCE)
    doc.add_page_break()
    doc.add_paragraph("Appendix A  Visual Results and Machine Learning Concepts", style="Heading 1")
    doc.add_paragraph("This appendix presents the final held-out classifier confusion matrix and supplementary machine-learning concept visuals. Figure A1 is an actual project result. Figures A2 to A11 are explanatory illustrations only; they are not experimental outputs of the ResNet-50 document-classification model.")
    picture(doc, Path("public/results_confusion_matrix.png"), "Figure A1. Confusion matrix for the final ResNet-50 classifier on the 522-document held-out test set.", 6.2)
    doc.add_page_break()
    figures = [
        ("01_simple_linear_regression.png", "Figure A2. Simple linear regression concept."),
        ("02_multiple_linear_regression.png", "Figure A3. Multiple linear regression concept."),
        ("03_polynomial_regression.png", "Figure A4. Polynomial regression concept."),
        ("04_residual_plot.png", "Figure A5. Residual-plot concept."),
        ("05_actual_vs_predicted.png", "Figure A6. Actual-versus-predicted diagnostic concept."),
        ("06_decision_tree.png", "Figure A7. Decision-tree classification concept."),
        ("07_knn_distance.png", "Figure A8. K-nearest-neighbors distance concept."),
        ("08_pca.png", "Figure A9. Principal-component-analysis concept."),
        ("09_svm_margin.png", "Figure A10. Support-vector-machine margin concept."),
        ("10_ann_layers.png", "Figure A11. Artificial-neural-network layer concept."),
    ]
    for index, (name, caption) in enumerate(figures):
        picture(doc, VISUALS / name, caption, 5.75)
        if index < len(figures) - 1 and index % 2 == 1: doc.add_page_break()
    doc.core_properties.title = "AI Powered OCR Document Analysis and Text Extraction System"
    doc.save(OUT)
    print(OUT.resolve())

if __name__ == "__main__": main()

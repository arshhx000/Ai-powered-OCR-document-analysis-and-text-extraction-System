from pathlib import Path
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches

SOURCE=Path("AI_Powered_OCR_Project_Report_Updated.docx")
OUT=Path("AI_Powered_OCR_Project_Report_Final.docx")
VIS=Path("public/project_visuals")

def picture(doc,path,caption,width=5.75):
    p=doc.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.add_run().add_picture(str(path),width=Inches(width))
    c=doc.add_paragraph(caption);c.alignment=WD_ALIGN_PARAGRAPH.CENTER
    for r in c.runs:r.italic=True

def main():
    doc=Document(SOURCE)
    doc.add_page_break()
    doc.add_paragraph("Appendix A  Project Model and Results Visuals",style="Heading 1")
    doc.add_paragraph("This appendix contains only figures derived from the implemented local OCR system, the Tobacco-3482 paired corpus, and the final ResNet-50 evaluation. It does not include unrelated regression, decision-tree, KNN, PCA, or SVM illustrations.")
    picture(doc,VIS/"01_project_pipeline.png","Figure A1. End-to-end local OCR document-analysis pipeline.")
    picture(doc,VIS/"02_dataset_split.png","Figure A2. Train, validation, and held-out test split for the 3,482-document paired corpus.")
    doc.add_page_break()
    picture(doc,VIS/"03_training_comparison.png","Figure A3. Test-accuracy improvement from initial frozen-backbone training to full ResNet-50 fine-tuning.")
    picture(doc,VIS/"05_overall_metrics.png","Figure A4. Overall metrics from the final 522-document held-out evaluation.")
    doc.add_page_break()
    picture(doc,VIS/"04_per_class_f1.png","Figure A5. Per-class F1 scores for the final ResNet-50 classifier.")
    picture(doc,Path("public/results_confusion_matrix.png"),"Figure A6. Confusion matrix for all 522 held-out test predictions.",6.2)
    doc.add_page_break()
    picture(doc,VIS/"06_review_routing.png","Figure A7. Confidence-aware routing to the unknown_needs_review state.")
    picture(doc,VIS/"07_system_architecture.png","Figure A8. Local FastAPI, ResNet-50, Tesseract, and Streamlit architecture.")
    doc.core_properties.title="AI Powered OCR Document Analysis and Text Extraction System"
    doc.save(OUT);print(OUT.resolve())
if __name__=="__main__":main()

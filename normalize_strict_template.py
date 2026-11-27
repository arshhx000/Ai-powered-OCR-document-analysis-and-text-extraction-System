"""Make a working copy of an OOXML Strict template for python-docx editing."""
from pathlib import Path
import zipfile
import re

SOURCE = Path(r"D:\Downlaod Brave\conference-template-a4.docx")
TARGET = Path("conference_template_working.docx")
REPLACEMENTS = {
    b"http://purl.oclc.org/ooxml/wordprocessingml/main": b"http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    b"http://purl.oclc.org/ooxml/officeDocument/relationships": b"http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    b"http://purl.oclc.org/ooxml/officeDocument/math": b"http://schemas.openxmlformats.org/officeDocument/2006/math",
    b"http://purl.oclc.org/ooxml/drawingml/main": b"http://schemas.openxmlformats.org/drawingml/2006/main",
    b"http://purl.oclc.org/ooxml/drawingml/wordprocessingDrawing": b"http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
    b"http://purl.oclc.org/ooxml/drawingml/picture": b"http://schemas.openxmlformats.org/drawingml/2006/picture",
}
with zipfile.ZipFile(SOURCE) as src, zipfile.ZipFile(TARGET, "w", zipfile.ZIP_DEFLATED) as dst:
    for item in src.infolist():
        data = src.read(item.filename)
        if item.filename.endswith((".xml", ".rels")):
            for old, new in REPLACEMENTS.items(): data = data.replace(old, new)
            # OOXML Strict writes several page values as points; Transitional
            # consumers use twips. Convert the working copy only.
            data = re.sub(rb'=\"([0-9]+(?:\.[0-9]+)?)pt\"', lambda m: b'=\"' + str(round(float(m.group(1)) * 20)).encode() + b'\"', data)
        dst.writestr(item, data)
print(TARGET.resolve())

from io import BytesIO

import pymupdf
from docx import Document


def extract_text(filename: str, data: bytes) -> str:
    """Return the text inside a PDF or Word (.docx) file."""
    name = filename.lower()
    if name.endswith(".pdf"):
        with pymupdf.open(stream=data, filetype="pdf") as pdf:
            return "\n".join(page.get_text() for page in pdf)
    if name.endswith(".docx"):
        doc = Document(BytesIO(data))
        lines = [p.text for p in doc.paragraphs]
        for table in doc.tables:
            for row in table.rows:
                lines += [cell.text for cell in row.cells]
        return "\n".join(lines)
    raise ValueError("Please upload a PDF or .docx file.")
from io import BytesIO

from docx import Document
from docx.oxml import OxmlElement
from docx.shared import Inches, Pt, RGBColor

from app.logger import timed

SECTIONS = {
    "resume_tips": "Resume improvements",
    "project_stories": "How to tell your project stories",
    "project_ideas": "Project ideas",
    "interview_steps": "Interview preparation",
    "networking_tips": "Networking",
}


def add_table(doc, headers, rows, widths):
    table = doc.add_table(rows=1, cols=len(headers), style="Light List Accent 1")
    table.autofit = False
    for values in [headers, *rows]:
        row = table.rows[0] if values is headers else table.add_row()
        for cell, value, width in zip(row.cells, values, widths):
            cell.text = value
            cell.width = Inches(width)
        props = row._tr.get_or_add_trPr()
        props.append(OxmlElement("w:cantSplit"))  # keep a row on one page
        if values is headers:
            props.append(OxmlElement("w:tblHeader"))  # repeat on every page


@timed
def build_report(result: dict) -> bytes:
    doc = Document()
    page = doc.sections[0]
    page.left_margin = page.right_margin = Inches(0.9)
    style = doc.styles["Normal"]
    style.font.name, style.font.size = "Calibri", Pt(11)
    for name in ("Title", "Heading 1"):
        doc.styles[name].font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)

    items = sorted(result["requirements"], key=lambda r: (r["evidenced"], not r["must_have"]))
    met = sum(r["evidenced"] for r in items)
    doc.add_heading("Skill Gap Report", 0)
    doc.add_paragraph(f"Your resume evidences {met} of {len(items)} job requirements. Gaps are listed first.")
    doc.add_heading("Requirements", 1)
    add_table(doc, ["Skill", "Priority", "Resume evidence"],
              [[r["skill"], "Must have" if r["must_have"] else "Good to have",
                r["evidence"] if r["evidenced"] else "Not evidenced"] for r in items],
              [1.8, 1.1, 3.8])
    for key, title in SECTIONS.items():
        doc.add_heading(title, 1)
        for line in result["plan"][key]:
            doc.add_paragraph(line, style="List Bullet")

#     doc.add_heading("ATS readiness estimate", 1)
#     doc.add_paragraph(f"Score: {ats['score']} / 100 (requirement coverage {ats['coverage']}%). "
#                       "This is a rule-based guide, not a real employer's ATS score or a callback prediction.")
#     add_table(doc, ["Check", "Result"],
#               [[name, "Pass" if ok else "Review"] for name, ok in ats["checks"]], [4.0, 1.5])
    buffer = BytesIO()
    doc.save(buffer)
    return buffer.getvalue()
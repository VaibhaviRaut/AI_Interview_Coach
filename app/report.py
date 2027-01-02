from io import BytesIO

from docx import Document

SECTIONS = {
    "resume_tips": "Resume improvements",
    "project_stories": "How to tell your project stories",
    "project_ideas": "Project ideas",
    "interview_steps": "Interview preparation",
    "networking_tips": "Networking",
}


def build_report(result: dict) -> bytes:
    doc = Document()
    doc.add_heading("Skill Gap Report", 0)
    doc.add_heading("Requirements", 1)
    table = doc.add_table(rows=1, cols=3, style="Light Grid Accent 1")
    for cell, text in zip(table.rows[0].cells, ["Skill", "Priority", "In resume"]):
        cell.text = text
    for item in result["requirements"]:
        cells = table.add_row().cells
        cells[0].text = item["skill"]
        cells[1].text = "Must have" if item["must_have"] else "Good to have"
        cells[2].text = item["evidence"] if item["evidenced"] else "Not evidenced"
    for key, title in SECTIONS.items():
        doc.add_heading(title, 1)
        for line in result["plan"][key]:
            doc.add_paragraph(line, style="List Bullet")
    buffer = BytesIO()
    doc.save(buffer)
    return buffer.getvalue()
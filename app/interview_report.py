from io import BytesIO

from docx import Document

from app.logger import timed


@timed
def build_interview_report(questions: list, answers: dict, review: dict) -> bytes:
    doc = Document()
    doc.add_heading("Interview Report", 0)
    doc.add_paragraph(review["summary"])
    doc.add_heading("Top things to improve", 1)
    for line in review["highlights"]:
        doc.add_paragraph(line, style="List Bullet")
    for i, (q, r) in enumerate(zip(questions, review["reviews"])):
        doc.add_heading(f"Question {i + 1} ({q['difficulty']}): {r['score']}/10", 1)
        for title, text in [("Question", q["question"]), ("Your answer", answers[i]),
                            ("What it asked", r["what_it_asked"]), ("Why this score", r["why"]),
                            ("What was missing", r["lacked"]), ("A better answer", r["better_answer"]),
                            ("Resources (verify these)", "; ".join(r["resources"]))]:
            doc.add_heading(title, 2)
            doc.add_paragraph(text)
    buffer = BytesIO()
    doc.save(buffer)
    return buffer.getvalue()
import re


def ats_check(resume: str, requirements: list[dict]) -> dict:
    """Rough, rule-based estimate. Real ATS products each work differently."""
    text = resume.lower()
    met = [r["evidenced"] for r in requirements]
    checks = [
        ("Email address", bool(re.search(r"\S+@\S+\.\w+", text)), 5),
        ("Phone number", bool(re.search(r"\+?\d[\d ()-]{8,}\d", text)), 5),
        ("Experience section", "experience" in text, 10),
        ("Education section", "education" in text, 5),
        ("Skills section", "skills" in text, 10),
        ("Measurable results (%, x)", len(re.findall(r"\d+\s*(%|x\b)", text)) >= 2, 10),
        ("Length 300-900 words", 300 <= len(text.split()) <= 900, 5),
    ]
    coverage = sum(met) / len(met) if met else 0
    score = round(coverage * 50 + sum(points for _, ok, points in checks if ok))
    return {"score": score, "coverage": round(coverage * 100),
            "checks": [(name, ok) for name, ok, _ in checks]}
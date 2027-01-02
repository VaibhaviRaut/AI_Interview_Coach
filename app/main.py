import logging

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException

from app.analyzer import analyze
from app.schemas import CandidateInput, SkillAnalysis

load_dotenv()
app = FastAPI(title="AI Interview Coach API")


@app.post("/analyze", response_model=SkillAnalysis)
def analyze_skills(candidate: CandidateInput):
    try:
        return analyze(candidate)
    except Exception:
        logging.exception("Skill analysis failed")
        raise HTTPException(502, "Analysis failed. Check the API terminal.")
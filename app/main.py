

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException

from app.analyzer import analyze, evaluate_answer, generate_questions
from app.logger import log
from app.schemas import (AnswerRequest, CandidateInput, Evaluation,
                         QuestionRequest, Questions, SkillAnalysis)

load_dotenv()
app = FastAPI(title="AI Interview Coach API")


def safely(step, request):
    try:
        return step(request)
    except Exception:
        log.exception("%s failed", step.__name__)
        raise HTTPException(502, "The AI step failed. Check the API terminal.")


@app.post("/analyze", response_model=SkillAnalysis)
def analyze_route(request: CandidateInput):
    return safely(analyze, request)


@app.post("/questions", response_model=Questions)
def questions_route(request: QuestionRequest):
    return safely(generate_questions, request)


@app.post("/evaluate", response_model=Evaluation)
def evaluate(request: AnswerRequest):
    return safely(evaluate_answer, request)





# from dotenv import load_dotenv
# from fastapi import FastAPI, HTTPException

# from app.analyzer import evaluate_answer, prepare_interview
# from app.logger import log
# from app.schemas import AnswerRequest, Evaluation, PrepareRequest, PrepareResponse

# load_dotenv()
# app = FastAPI(title="AI Interview Coach API")


# def safely(step, request):
#     try:
#         return step(request)
#     except Exception:
#         log.exception("%s failed", step.__name__)
#         raise HTTPException(502, "The AI step failed. Check the API terminal.")


# @app.post("/prepare", response_model=PrepareResponse)
# def prepare(request: PrepareRequest):
#     return safely(prepare_interview, request)


# @app.post("/evaluate", response_model=Evaluation)
# def evaluate(request: AnswerRequest):
#     return safely(evaluate_answer, request)








# import logging

# from dotenv import load_dotenv
# from fastapi import FastAPI, HTTPException

# from app.analyzer import analyze
# from app.schemas import CandidateInput, SkillAnalysis

# load_dotenv()
# app = FastAPI(title="AI Interview Coach API")


# @app.post("/analyze", response_model=SkillAnalysis)
# def analyze_skills(candidate: CandidateInput):
#     try:
#         return analyze(candidate)
#     except Exception:
#         logging.exception("Skill analysis failed")
#         raise HTTPException(502, "Analysis failed. Check the API terminal.")
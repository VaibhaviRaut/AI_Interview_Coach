"""Coordinates the LLM steps."""
from app.llm import run_llm
from app.schemas import (AnswerRequest, CandidateInput, Evaluation,
                         QuestionRequest, Questions, SkillAnalysis)


def analyze(candidate: CandidateInput) -> SkillAnalysis:
    return run_llm("skill_analysis", candidate.model_dump(), SkillAnalysis)


def generate_questions(request: QuestionRequest) -> Questions:
    inputs = {**request.model_dump(exclude={"gaps", "count"}),
              "gaps": ", ".join(request.gaps), "count": str(request.count)}
    result = run_llm("questions", inputs, Questions)
    return Questions(questions=result.questions[: request.count])


def evaluate_answer(request: AnswerRequest) -> Evaluation:
    inputs = {**request.model_dump(), "criteria": "; ".join(request.criteria)}
    return run_llm("evaluation", inputs, Evaluation)
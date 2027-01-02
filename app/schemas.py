from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class CandidateInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    resume: str = Field(min_length=100, max_length=20000)
    job_description: str = Field(min_length=100, max_length=10000)


class Requirement(BaseModel):
    skill: str = Field(description="Short name, at most 4 words")
    category: str = Field(description="Technical, Tools, Domain or Soft skills")
    must_have: bool
    evidenced: bool
    evidence: str = Field(description="Resume proof, at most 12 words, or empty")


class PrepPlan(BaseModel):
    resume_tips: list[str]
    project_ideas: list[str]
    project_stories: list[str] = Field(description="Existing resume projects told in STAR form for this job")
    interview_steps: list[str]
    networking_tips: list[str]


class SkillAnalysis(BaseModel):
    demonstrated_skills: list[str]
    requirements: list[Requirement]
    plan: PrepPlan


class QuestionRequest(CandidateInput):
    gaps: list[str]
    count: int = Field(default=3, ge=1, le=5)


class Question(BaseModel):
    question: str
    difficulty: Literal["Easy", "Medium", "Hard"]
    criteria: list[str] = Field(description="2 to 4 things a good answer includes")


class Questions(BaseModel):
    questions: list[Question]


class AnswerRequest(BaseModel):
    question: str = Field(min_length=5, max_length=1000)
    answer: str = Field(min_length=10, max_length=5000)
    criteria: list[str] = Field(min_length=1)


class Evaluation(BaseModel):
    score: int = Field(description="1 to 10")
    strength: str
    improvement: str
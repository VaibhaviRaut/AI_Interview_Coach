

# VERSION 3 CODE:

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












# VERSION 2 CODE:

# from pydantic import BaseModel, ConfigDict, Field


# class CandidateInput(BaseModel):
#     model_config = ConfigDict(str_strip_whitespace=True)

#     resume: str = Field(min_length=100, max_length=20000)
#     job_description: str = Field(min_length=100, max_length=10000)


# class Requirement(BaseModel):
#     skill: str
#     evidenced: bool
#     evidence: str = Field(description="Short proof from the resume, or empty if none")


# class SkillAnalysis(BaseModel):
#     demonstrated_skills: list[str]
#     requirements: list[Requirement]






# BASIC VERSION CODE:

# from pydantic import BaseModel, ConfigDict, Field


# class CandidateInput(BaseModel):
#     model_config = ConfigDict(str_strip_whitespace=True)

#     resume: str = Field(min_length=100, max_length=20000)
#     job_description: str = Field(min_length=100, max_length=10000)



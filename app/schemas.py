
# VERSION 2 CODE:

from pydantic import BaseModel, ConfigDict, Field


class CandidateInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    resume: str = Field(min_length=100, max_length=20000)
    job_description: str = Field(min_length=100, max_length=10000)


class Requirement(BaseModel):
    skill: str
    evidenced: bool
    evidence: str = Field(description="Short proof from the resume, or empty if none")


class SkillAnalysis(BaseModel):
    demonstrated_skills: list[str]
    requirements: list[Requirement]






# BASIC VERSION CODE:

# from pydantic import BaseModel, ConfigDict, Field


# class CandidateInput(BaseModel):
#     model_config = ConfigDict(str_strip_whitespace=True)

#     resume: str = Field(min_length=100, max_length=20000)
#     job_description: str = Field(min_length=100, max_length=10000)



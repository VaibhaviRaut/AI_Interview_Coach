from pydantic import BaseModel, ConfigDict, Field


class CandidateInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    resume: str = Field(min_length=100, max_length=20000)
    job_description: str = Field(min_length=100, max_length=10000)
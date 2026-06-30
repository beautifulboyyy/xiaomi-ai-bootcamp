from typing import Literal

from pydantic import BaseModel, Field


ArchiveStatus = Literal["候选", "淘汰", "待定"]
FeedbackType = Literal["认可", "不认可"]
SortBy = Literal["overall", "education", "project", "internship", "skill"]


DEFAULT_WEIGHTS = {
    "education": 15,
    "project": 35,
    "internship": 20,
    "skill": 30,
}


class JDCreate(BaseModel):
    title: str = Field(min_length=1)
    education_requirement: str = Field(min_length=1)
    experience_requirement: str = Field(min_length=1)
    required_skills: list[str] = Field(min_length=1)
    bonus_skills: list[str] = Field(default_factory=list)
    responsibilities: str = Field(min_length=1)
    requirements: str = Field(min_length=1)


class JDRead(JDCreate):
    id: int
    is_preset: bool


class SessionCreate(BaseModel):
    jd_id: int


class ScreeningSessionRead(BaseModel):
    id: int
    jd_id: int
    status: str
    weights: dict[str, int]

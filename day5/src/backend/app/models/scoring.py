from typing import Literal

from pydantic import BaseModel, Field

Confidence = Literal["high", "medium", "low"]


class DimensionScore(BaseModel):
    score: int = Field(ge=1, le=10)
    summary: str = Field(min_length=1)
    confidence: Confidence


class AIScoreResult(BaseModel):
    candidate_name: str = Field(min_length=1)
    overall_summary: str = Field(min_length=1)
    学历: DimensionScore
    项目: DimensionScore
    实习: DimensionScore
    技能: DimensionScore

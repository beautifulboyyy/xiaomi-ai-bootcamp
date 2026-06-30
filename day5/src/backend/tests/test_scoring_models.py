import pytest
from pydantic import ValidationError

from app.models.scoring import AIScoreResult


VALID_SCORE = {
    "candidate_name": "李芳",
    "overall_summary": "项目强，岗位匹配度高。",
    "学历": {"score": 7, "summary": "本科专业对口。", "confidence": "high"},
    "项目": {"score": 9, "summary": "RAG 项目完整。", "confidence": "high"},
    "实习": {"score": 8, "summary": "AI 实习匹配。", "confidence": "medium"},
    "技能": {"score": 9, "summary": "技能覆盖完整。", "confidence": "high"},
}


def test_valid_ai_score_result():
    result = AIScoreResult.model_validate(VALID_SCORE)
    assert result.项目.score == 9


def test_rejects_missing_dimension():
    payload = dict(VALID_SCORE)
    payload.pop("技能")
    with pytest.raises(ValidationError):
        AIScoreResult.model_validate(payload)


def test_rejects_score_out_of_range():
    payload = dict(VALID_SCORE)
    payload["学历"] = {"score": 11, "summary": "过高。", "confidence": "high"}
    with pytest.raises(ValidationError):
        AIScoreResult.model_validate(payload)

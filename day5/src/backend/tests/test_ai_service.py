import json
from types import SimpleNamespace

import pytest

from app.services.ai_service import AIService, build_scoring_prompt


class FakeCompletions:
    def __init__(self, content: str):
        self.content = content
        self.calls = []

    async def create(self, **kwargs):
        self.calls.append(kwargs)
        return SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(content=self.content),
                )
            ]
        )


def make_service(content: str):
    service = object.__new__(AIService)
    service.settings = SimpleNamespace(model_name="test-model")
    completions = FakeCompletions(content)
    service.client = SimpleNamespace(chat=SimpleNamespace(completions=completions))
    return service, completions


def test_scoring_prompt_requests_short_summaries():
    prompt = build_scoring_prompt("JD", "简历", ["偏好"])

    assert "overall_summary 不超过 20 个中文字符" in prompt
    assert "summary 不超过 20 个中文字符" in prompt
    assert "只输出 JSON" in prompt


@pytest.mark.asyncio
async def test_score_resume_limits_completion_tokens():
    content = json.dumps(
        {
            "candidate_name": "李芳",
            "overall_summary": "项目和技能贴近 JD",
            "学历": {"score": 8, "summary": "硕士专业相关", "confidence": "high"},
            "项目": {"score": 9, "summary": "推荐系统项目匹配", "confidence": "high"},
            "实习": {"score": 7, "summary": "实习需追问", "confidence": "medium"},
            "技能": {"score": 9, "summary": "Python 和 RAG 覆盖", "confidence": "high"},
        },
        ensure_ascii=False,
    )
    service, completions = make_service(content)

    await service.score_resume("JD", "简历", [])

    assert completions.calls[0]["max_tokens"] == 360


@pytest.mark.asyncio
async def test_archive_advice_limits_completion_tokens():
    content = json.dumps(
        {
            "priority": "优先面试",
            "comparison_summary": "项目和技能证据最贴近 JD",
            "strengths": ["项目成果可量化"],
            "risks": ["实习深度需验证"],
            "interview_questions": ["追问项目指标来源"],
            "archive_recommendation": "候选",
        },
        ensure_ascii=False,
    )
    service, completions = make_service(content)

    await service.generate_archive_advice("上下文")

    assert completions.calls[0]["max_tokens"] == 300


@pytest.mark.asyncio
async def test_feedback_summaries_limit_completion_tokens():
    service, completions = make_service("更看重项目落地证据")

    await service.summarize_feedback("上下文", "认可", "项目证据扎实")
    await service.summarize_advice_feedback({"priority": "优先面试"}, "认可", "判断一致")

    assert completions.calls[0]["max_tokens"] == 80
    assert completions.calls[1]["max_tokens"] == 80

import json

from openai import AsyncOpenAI

from app.config import Settings
from app.models.scoring import AIScoreResult

SCORING_MAX_TOKENS = 360
ARCHIVE_ADVICE_MAX_TOKENS = 300
FEEDBACK_SUMMARY_MAX_TOKENS = 80


class AIService:
    def __init__(self, settings: Settings):
        if not settings.openai_api_key:
            raise ValueError("OPENAI_API_KEY is required")
        self.settings = settings
        self.client = AsyncOpenAI(api_key=settings.openai_api_key, base_url=settings.openai_base_url)

    async def score_resume(self, jd_text: str, resume_text: str, preferences: list[str]) -> AIScoreResult:
        prompt = build_scoring_prompt(jd_text, resume_text, preferences)
        response = await self.client.chat.completions.create(
            model=self.settings.model_name,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
            temperature=0.1,
            max_tokens=SCORING_MAX_TOKENS,
        )
        content = response.choices[0].message.content or "{}"
        return AIScoreResult.model_validate(json.loads(content))

    async def generate_archive_advice(self, context: str) -> dict:
        prompt = build_archive_advice_prompt(context)
        response = await self.client.chat.completions.create(
            model=self.settings.model_name,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
            temperature=0.1,
            max_tokens=ARCHIVE_ADVICE_MAX_TOKENS,
        )
        return json.loads(response.choices[0].message.content or "{}")

    async def summarize_advice_feedback(self, advice: dict, feedback_type: str, hr_reason: str) -> str:
        prompt = (
            "你是一位 HR 偏好总结助手。请基于归档 AI 建议和 HR 反馈，"
            "生成一句简洁偏好总结，用于后续简历筛选和归档建议。\n\n"
            f"建议：{json.dumps(advice, ensure_ascii=False)}\n"
            f"反馈类型：{feedback_type}\n"
            f"HR 原因：{hr_reason}"
        )
        response = await self.client.chat.completions.create(
            model=self.settings.model_name,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            max_tokens=FEEDBACK_SUMMARY_MAX_TOKENS,
        )
        return (response.choices[0].message.content or "").strip()

    async def summarize_feedback(self, context: str, feedback_type: str, hr_reason: str) -> str:
        prompt = (
            "你是一位 HR 偏好总结助手。请基于候选人评分上下文和 HR 反馈，"
            "生成一句简洁的筛选偏好总结，用于下次简历粗筛。只输出一句话。\n\n"
            f"反馈类型：{feedback_type}\n"
            f"HR 原因：{hr_reason}\n"
            f"候选人上下文：{context}"
        )
        response = await self.client.chat.completions.create(
            model=self.settings.model_name,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            max_tokens=FEEDBACK_SUMMARY_MAX_TOKENS,
        )
        return (response.choices[0].message.content or "").strip()


def build_scoring_prompt(jd_text: str, resume_text: str, preferences: list[str]) -> str:
    preference_text = "\n".join(f"{index + 1}. {item}" for index, item in enumerate(preferences)) or "暂无历史偏好。"
    return f"""你是 HR 初筛助手。基于 JD 和简历输出精简评分 JSON。

历史 HR 偏好：
{preference_text}

JD：
{jd_text}

简历：
{resume_text}

要求：
- 4 个维度打 1-10 整数分：学历、项目、实习、技能。
- overall_summary 不超过 20 个中文字符。
- summary 不超过 20 个中文字符，必须引用简历证据。
- confidence 只能是 high、medium、low。
- 只输出 JSON，不要解释。

JSON 格式：
{{
  "candidate_name": "候选人姓名",
  "overall_summary": "项目技能匹配，实习待验证",
  "学历": {{"score": 7, "summary": "硕士专业相关", "confidence": "high"}},
  "项目": {{"score": 9, "summary": "RAG 项目匹配", "confidence": "high"}},
  "实习": {{"score": 8, "summary": "AI 实习相关", "confidence": "medium"}},
  "技能": {{"score": 9, "summary": "Python/LLM 覆盖", "confidence": "high"}}
}}
"""


def build_archive_advice_prompt(context: str) -> str:
    return f"""你是一位资深 HR 评估助手。请基于已有候选人评分 JSON 做归档评估建议，不要重新打分。

{context}

输出要求：
- 只写可行动判断，不写铺垫、客套或长篇解释。
- priority 使用短决策语，例如“优先面试”“保留对比”“暂不推进”。
- comparison_summary 不超过 60 个中文字符，直接说明最关键依据。
- strengths、risks、interview_questions 每类最多 2 条。
- 每条不超过 30 个中文字符，优先写可验证证据或面试动作。

请严格输出 JSON：
{{
  "priority": "优先面试",
  "comparison_summary": "候选人项目和技能证据最贴近 JD",
  "strengths": ["项目成果可量化", "必备技能覆盖完整"],
  "risks": ["实习深度需验证"],
  "interview_questions": ["追问项目指标来源"],
  "archive_recommendation": "候选"
}}

archive_recommendation 只能是 候选、待定、淘汰。
"""

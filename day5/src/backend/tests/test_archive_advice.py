from app.models.scoring import DimensionScore, AIScoreResult
from app.services.ai_service import build_archive_advice_prompt


class FakeAIService:
    async def generate_archive_advice(self, context):
        assert "李芳" in context
        return {
            "priority": "优先面试李芳",
            "comparison_summary": "李芳项目和技能更贴近 JD。",
            "strengths": ["项目强", "技能强"],
            "risks": ["实习深度需追问"],
            "interview_questions": ["请展开推荐系统项目的指标收益。"],
            "archive_recommendation": "候选",
        }

    async def summarize_advice_feedback(self, advice, feedback_type, hr_reason):
        return f"{feedback_type}: {hr_reason}"


class EmptyFeedbackSummaryAIService(FakeAIService):
    async def summarize_advice_feedback(self, advice, feedback_type, hr_reason):
        return ""


def _seed_scored_candidate(client, tmp_path, monkeypatch):
    session = client.post("/api/sessions", json={"jd_id": client.get("/api/jds").json()[0]["id"]}).json()
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "test.db"))
    from app.config import get_settings
    from app.db.connection import connect
    from app.repositories import archive_repo, resume_repo, score_repo

    get_settings.cache_clear()
    with connect() as conn:
        resume = resume_repo.create_resume(conn, session["id"], "resume.pdf", "李芳", "简历文本")
        score_repo.upsert_score(
            conn,
            resume["id"],
            AIScoreResult(
                candidate_name="李芳",
                overall_summary="与 JD 匹配。",
                学历=DimensionScore(score=9, summary="985 硕士。", confidence="high"),
                项目=DimensionScore(score=9, summary="推荐系统项目。", confidence="high"),
                实习=DimensionScore(score=8, summary="两段实习。", confidence="high"),
                技能=DimensionScore(score=9, summary="Python 熟练。", confidence="high"),
            ),
        )
        archive_repo.set_archive_status(conn, resume["id"], "候选")
        conn.commit()
        return session["id"], resume["id"]


def test_creates_fetches_and_feedbacks_archive_advice(client, tmp_path, monkeypatch):
    session_id, resume_id = _seed_scored_candidate(client, tmp_path, monkeypatch)
    from app.main import app
    from app.api import routes_archive_advice

    app.dependency_overrides[routes_archive_advice.get_ai_service] = lambda: FakeAIService()
    try:
        create_response = client.post(
            f"/api/sessions/{session_id}/archive/advice",
            json={"archive_status": "候选", "resume_ids": [resume_id]},
        )
        assert create_response.status_code == 200
        advice = create_response.json()
        assert advice["advice_json"]["priority"] == "优先面试李芳"

        fetch_response = client.get(f"/api/sessions/{session_id}/archive/advice?status=候选&resume_ids={resume_id}")
        assert fetch_response.status_code == 200
        assert fetch_response.json()["id"] == advice["id"]

        feedback_response = client.post(
            f"/api/archive-advices/{advice['id']}/feedback",
            json={"feedback_type": "认可", "hr_reason": "建议符合我的判断"},
        )
        assert feedback_response.status_code == 200
        assert "建议符合我的判断" in feedback_response.json()["preference_summary"]
    finally:
        app.dependency_overrides.clear()


def test_archive_advice_feedback_uses_fallback_when_ai_summary_is_empty(client, tmp_path, monkeypatch):
    session_id, resume_id = _seed_scored_candidate(client, tmp_path, monkeypatch)
    from app.main import app
    from app.api import routes_archive_advice

    app.dependency_overrides[routes_archive_advice.get_ai_service] = lambda: EmptyFeedbackSummaryAIService()
    try:
        advice = client.post(
            f"/api/sessions/{session_id}/archive/advice",
            json={"archive_status": "候选", "resume_ids": [resume_id]},
        ).json()

        feedback_response = client.post(
            f"/api/archive-advices/{advice['id']}/feedback",
            json={"feedback_type": "认可", "hr_reason": "更看重项目落地证据"},
        )

        assert feedback_response.status_code == 200
        assert feedback_response.json()["preference_summary"] == "认可归档建议：更看重项目落地证据"
        preferences = client.get("/api/feedback-preferences").json()
        assert preferences[-1]["summary"] == "认可归档建议：更看重项目落地证据"
    finally:
        app.dependency_overrides.clear()


def test_archive_advice_prompt_requests_concise_decision_json():
    prompt = build_archive_advice_prompt("归档状态：候选\n候选人评分 JSON：[]")

    assert "comparison_summary 不超过 60 个中文字符" in prompt
    assert "strengths、risks、interview_questions 每类最多 2 条" in prompt
    assert "每条不超过 30 个中文字符" in prompt
    assert "只写可行动判断" in prompt

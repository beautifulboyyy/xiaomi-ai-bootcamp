from app.models.scoring import AIScoreResult
from app.repositories import resume_repo
from app.services.scoring_service import score_session_stream, score_with_retries


class FakeAIService:
    async def score_resume(self, jd_text, resume_text, preferences):
        return AIScoreResult.model_validate(
            {
                "candidate_name": "李芳",
                "overall_summary": "匹配。",
                "学历": {"score": 7, "summary": "本科。", "confidence": "high"},
                "项目": {"score": 9, "summary": "RAG。", "confidence": "high"},
                "实习": {"score": 8, "summary": "AI 实习。", "confidence": "medium"},
                "技能": {"score": 9, "summary": "Python。", "confidence": "high"},
            }
        )


async def test_score_session_stream_yields_expected_events(client):
    jd = client.get("/api/jds").json()[0]
    session = client.post("/api/sessions", json={"jd_id": jd["id"]}).json()

    from app.db.connection import connect

    with connect() as conn:
        resume_repo.create_resume(conn, session["id"], "李芳-简历.pdf", "李芳", "李芳\nRAG 项目")
        conn.commit()

        events = []
        async for message in score_session_stream(conn, session["id"], FakeAIService()):
            events.append(message["event"])

    assert events[0] == "started"
    assert "score_completed" in events
    assert events[-1] == "completed"


class RetryAfterError(Exception):
    def __init__(self, retry_after: str):
        self.response = type("Response", (), {"headers": {"retry-after": retry_after}})()


class FlakyAIService:
    def __init__(self):
        self.calls = 0

    async def score_resume(self, jd_text, resume_text, preferences):
        self.calls += 1
        if self.calls == 1:
            raise RetryAfterError("7")
        return AIScoreResult.model_validate(
            {
                "candidate_name": "李芳",
                "overall_summary": "匹配。",
                "学历": {"score": 7, "summary": "本科。", "confidence": "high"},
                "项目": {"score": 9, "summary": "RAG。", "confidence": "high"},
                "实习": {"score": 8, "summary": "AI 实习。", "confidence": "medium"},
                "技能": {"score": 9, "summary": "Python。", "confidence": "high"},
            }
        )


async def test_score_with_retries_uses_retry_after_header(monkeypatch):
    sleeps = []

    async def fake_sleep(seconds):
        sleeps.append(seconds)

    monkeypatch.setattr("app.services.scoring_service.asyncio.sleep", fake_sleep)

    service = FlakyAIService()
    result = await score_with_retries(service, "JD", "简历", [], max_retries=1, validation_retries=0)

    assert result.candidate_name == "李芳"
    assert service.calls == 2
    assert sleeps == [7]

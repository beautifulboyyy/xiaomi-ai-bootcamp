from app.models.scoring import AIScoreResult, DimensionScore


def _create_session(client):
    jd = client.get("/api/jds").json()[0]
    return client.post("/api/sessions", json={"jd_id": jd["id"]}).json()


def _insert_scored_resume(tmp_path, monkeypatch, session_id, name, status):
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "test.db"))
    from app.config import get_settings
    from app.db.connection import connect
    from app.repositories import archive_repo, resume_repo, score_repo

    get_settings.cache_clear()
    with connect() as conn:
        resume = resume_repo.create_resume(conn, session_id, f"{name}.pdf", name, f"{name} 简历文本")
        score_repo.upsert_score(
            conn,
            resume["id"],
            AIScoreResult(
                candidate_name=name,
                overall_summary="与 JD 匹配。",
                学历=DimensionScore(score=8, summary="985 高校。", confidence="high"),
                项目=DimensionScore(score=9, summary="项目强。", confidence="high"),
                实习=DimensionScore(score=7, summary="一段实习。", confidence="medium"),
                技能=DimensionScore(score=9, summary="Python 熟练。", confidence="high"),
            ),
        )
        archive_repo.set_archive_status(conn, resume["id"], status)


def test_lists_archive_candidates_by_status(client, tmp_path, monkeypatch):
    session = _create_session(client)
    _insert_scored_resume(tmp_path, monkeypatch, session["id"], "李芳", "候选")
    _insert_scored_resume(tmp_path, monkeypatch, session["id"], "王强", "待定")

    response = client.get(f"/api/sessions/{session['id']}/archive?status=候选")

    assert response.status_code == 200
    data = response.json()
    assert [item["candidate_name"] for item in data] == ["李芳"]
    assert data[0]["archive_status"] == "候选"
    assert data[0]["tags"]

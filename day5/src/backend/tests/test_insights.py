def test_insights_counts_unscored_resumes_without_calling_them_failures(client):
    jd_id = client.get("/api/jds").json()[0]["id"]
    session = client.post("/api/sessions", json={"jd_id": jd_id}).json()

    from app.config import get_settings
    from app.db.connection import connect
    from app.repositories import resume_repo

    get_settings.cache_clear()
    with connect() as conn:
        resume_repo.create_resume(conn, session["id"], "resume.pdf", "候选人", "简历文本")
        conn.commit()

    response = client.get(f"/api/sessions/{session['id']}/insights")

    assert response.status_code == 200
    stats = response.json()["scoring_stats"]
    assert stats["total_resumes"] == 1
    assert stats["scored_count"] == 0
    assert stats["unscored_count"] == 1
    assert "failed_count" not in stats


def test_insights_ignores_blank_preference_summaries(client):
    jd_id = client.get("/api/jds").json()[0]["id"]
    session = client.post("/api/sessions", json={"jd_id": jd_id}).json()

    from app.config import get_settings
    from app.db.connection import connect

    get_settings.cache_clear()
    with connect() as conn:
        conn.execute("INSERT INTO feedback_preferences (summary) VALUES ('')")
        conn.execute("INSERT INTO feedback_preferences (summary) VALUES ('  ')")
        conn.execute("INSERT INTO feedback_preferences (summary) VALUES ('更看重项目证据')")
        conn.commit()

    response = client.get(f"/api/sessions/{session['id']}/insights")

    assert response.status_code == 200
    assert [item["summary"] for item in response.json()["preferences_timeline"]] == ["更看重项目证据"]


def test_insights_returns_404_for_missing_session(client):
    response = client.get("/api/sessions/999999/insights")

    assert response.status_code == 404
    assert response.json()["detail"] == "Session not found"

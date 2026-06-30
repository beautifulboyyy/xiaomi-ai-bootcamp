def test_lists_five_preset_jds(client):
    response = client.get("/api/jds")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 5
    assert data[0]["title"]


def test_creates_jd_and_session(client):
    jd_payload = {
        "title": "测试岗位",
        "education_requirement": "本科",
        "experience_requirement": "不限",
        "required_skills": ["Python"],
        "bonus_skills": ["FastAPI"],
        "responsibilities": "负责测试系统开发。",
        "requirements": "能独立完成开发任务。",
    }
    jd_response = client.post("/api/jds", json=jd_payload)
    assert jd_response.status_code == 200
    jd_id = jd_response.json()["id"]

    session_response = client.post("/api/sessions", json={"jd_id": jd_id})
    assert session_response.status_code == 200
    session = session_response.json()
    assert session["jd_id"] == jd_id
    assert session["weights"]["project"] == 35

    detail_response = client.get(f"/api/sessions/{session['id']}")
    assert detail_response.status_code == 200
    detail = detail_response.json()
    assert detail["session"]["id"] == session["id"]
    assert detail["jd"]["id"] == jd_id
    assert detail["resumes"] == []
    assert detail["rankings"] == []

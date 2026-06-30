def test_custom_jd_can_be_soft_deleted_and_hidden(client):
    payload = {
        "title": "可删除岗位",
        "education_requirement": "本科",
        "experience_requirement": "不限",
        "required_skills": ["Python"],
        "bonus_skills": [],
        "responsibilities": "负责系统开发。",
        "requirements": "能独立完成任务。",
    }
    created = client.post("/api/jds", json=payload).json()
    session = client.post("/api/sessions", json={"jd_id": created["id"]}).json()

    delete_response = client.delete(f"/api/jds/{created['id']}")
    assert delete_response.status_code == 200
    assert delete_response.json()["deleted"] is True

    listed = client.get("/api/jds").json()
    assert created["id"] not in {item["id"] for item in listed}

    detail = client.get(f"/api/sessions/{session['id']}")
    assert detail.status_code == 200
    assert detail.json()["jd"]["id"] == created["id"]


def test_preset_jd_cannot_be_deleted(client):
    preset = client.get("/api/jds").json()[0]

    response = client.delete(f"/api/jds/{preset['id']}")

    assert response.status_code == 400
    assert "Preset JD cannot be deleted" in response.text
    listed = client.get("/api/jds").json()
    assert preset["id"] in {item["id"] for item in listed}

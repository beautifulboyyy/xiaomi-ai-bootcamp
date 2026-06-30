from pathlib import Path


def test_upload_generated_mock_pdf(client):
    jd = client.get("/api/jds").json()[0]
    session = client.post("/api/sessions", json={"jd_id": jd["id"]}).json()
    pdf_path = Path(__file__).resolve().parents[3] / "input" / "李芳-简历.pdf"
    with pdf_path.open("rb") as fh:
        response = client.post(
            f"/api/sessions/{session['id']}/resumes",
            files=[("files", ("李芳-简历.pdf", fh, "application/pdf"))],
        )
    assert response.status_code == 200
    data = response.json()
    assert len(data["uploaded"]) == 1
    assert data["uploaded"][0]["candidate_name"] == "李芳"
    assert data["failed"] == []

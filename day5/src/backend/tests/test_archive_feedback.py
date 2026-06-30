from app.repositories.feedback_repo import add_preference, enforce_preference_limit, list_preferences
from app.models.scoring import AIScoreResult, DimensionScore
from app.services.feedback_service import submit_feedback


class EmptySummaryAIService:
    async def summarize_feedback(self, context, feedback_type, hr_reason):
        return ""


def test_archive_status_update(client):
    response = client.patch("/api/resumes/1/archive", json={"status": "候选"})
    assert response.status_code in {200, 404}


def test_feedback_preferences_fifo(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "test.db"))
    from app.config import get_settings
    from app.db.connection import connect
    from app.db.schema import init_schema

    get_settings.cache_clear()
    with connect() as conn:
        init_schema(conn)
        jd_cursor = conn.execute(
            """
            INSERT INTO job_descriptions (
              title, education_requirement, experience_requirement,
              required_skills_json, bonus_skills_json, responsibilities, requirements
            ) VALUES ('测试岗位', '本科', '不限', '["Python"]', '[]', '负责测试', '能开发')
            """
        )
        session_cursor = conn.execute(
            "INSERT INTO screening_sessions (jd_id, weights_json) VALUES (?, ?)",
            (jd_cursor.lastrowid, '{"education": 15, "project": 35, "internship": 20, "skill": 30}'),
        )
        resume_cursor = conn.execute(
            """
            INSERT INTO resumes (session_id, original_filename, candidate_name, extracted_text, upload_status)
            VALUES (?, 'resume.pdf', '候选人', '简历文本', 'uploaded')
            """,
            (session_cursor.lastrowid,),
        )
        for i in range(12):
            cursor = conn.execute(
                "INSERT INTO feedbacks (resume_id, feedback_type, hr_reason, ai_summary) VALUES (?, '认可', '原因', ?)",
                (resume_cursor.lastrowid, f"总结 {i}"),
            )
            add_preference(conn, cursor.lastrowid, f"总结 {i}")
        enforce_preference_limit(conn)
        preferences = list_preferences(conn)
        assert len(preferences) == 10
        assert preferences[0]["summary"] == "总结 2"


def test_feedback_preferences_survive_session_history_cleanup(client):
    jd_id = client.get("/api/jds").json()[0]["id"]
    session = client.post("/api/sessions", json={"jd_id": jd_id}).json()

    from app.config import get_settings
    from app.db.connection import connect
    from app.repositories import feedback_repo, resume_repo

    get_settings.cache_clear()
    with connect() as conn:
        resume = resume_repo.create_resume(conn, session["id"], "resume.pdf", "候选人", "简历文本")
        feedback = feedback_repo.create_feedback(conn, resume["id"], "认可", "原因", "偏好总结")
        feedback_repo.add_preference(conn, feedback["id"], "偏好总结")
        conn.commit()

    cleanup_response = client.delete(f"/api/sessions/{session['id']}/history")
    assert cleanup_response.status_code == 200

    preferences = client.get("/api/feedback-preferences").json()
    assert [item["summary"] for item in preferences] == ["偏好总结"]


def test_feedback_preference_delete_is_soft_delete(client):
    from app.config import get_settings
    from app.db.connection import connect
    from app.repositories import feedback_repo

    get_settings.cache_clear()
    with connect() as conn:
        preference = feedback_repo.add_preference(conn, None, "不再采纳的偏好")
        conn.commit()

    delete_response = client.delete(f"/api/feedback-preferences/{preference['id']}")
    assert delete_response.status_code == 200
    assert delete_response.json()["deleted"] is True

    assert client.get("/api/feedback-preferences").json() == []

    with connect() as conn:
        row = conn.execute(
            "SELECT deleted_at FROM feedback_preferences WHERE id = ?",
            (preference["id"],),
        ).fetchone()
    assert row["deleted_at"] is not None


def test_resume_feedback_uses_fallback_when_ai_summary_is_empty(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "test.db"))
    from app.config import get_settings
    from app.db.connection import connect
    from app.db.schema import init_schema
    from app.repositories import jd_repo, resume_repo, score_repo

    get_settings.cache_clear()
    with connect() as conn:
        init_schema(conn)
        jd = conn.execute(
            """
            INSERT INTO job_descriptions (
              title, education_requirement, experience_requirement,
              required_skills_json, bonus_skills_json, responsibilities, requirements
            ) VALUES ('AI 工程师', '本科', '不限', '["Python"]', '[]', '开发 AI 应用', '熟悉 Python')
            """
        )
        session = conn.execute(
            "INSERT INTO screening_sessions (jd_id, weights_json) VALUES (?, ?)",
            (jd.lastrowid, '{"education": 15, "project": 35, "internship": 20, "skill": 30}'),
        )
        resume = resume_repo.create_resume(conn, session.lastrowid, "resume.pdf", "候选人", "简历文本")
        score_repo.upsert_score(
            conn,
            resume["id"],
            AIScoreResult(
                candidate_name="候选人",
                overall_summary="项目匹配",
                学历=DimensionScore(score=8, summary="本科相关", confidence="high"),
                项目=DimensionScore(score=9, summary="AI 项目", confidence="high"),
                实习=DimensionScore(score=7, summary="实习相关", confidence="medium"),
                技能=DimensionScore(score=9, summary="Python 熟练", confidence="high"),
            ),
        )

        feedback = awaitable_submit_feedback(conn, resume["id"])
        conn.commit()
        preferences = list_preferences(conn)

    assert feedback["ai_summary"] == "认可简历反馈：更看重项目落地证据"
    assert preferences[-1]["summary"] == "认可简历反馈：更看重项目落地证据"


def awaitable_submit_feedback(conn, resume_id: int):
    import asyncio

    return asyncio.run(submit_feedback(conn, EmptySummaryAIService(), resume_id, "认可", "更看重项目落地证据"))


def test_feedback_preferences_backfill_blank_source_summaries(client):
    from app.config import get_settings
    from app.db.connection import connect

    get_settings.cache_clear()
    with connect() as conn:
        jd_id = conn.execute(
            """
            INSERT INTO job_descriptions (
              title, education_requirement, experience_requirement,
              required_skills_json, bonus_skills_json, responsibilities, requirements
            ) VALUES ('AI 工程师', '本科', '不限', '["Python"]', '[]', '开发 AI 应用', '熟悉 Python')
            """
        ).lastrowid
        session_id = conn.execute(
            "INSERT INTO screening_sessions (jd_id, weights_json) VALUES (?, ?)",
            (jd_id, '{"education": 15, "project": 35, "internship": 20, "skill": 30}'),
        ).lastrowid
        resume_id = conn.execute(
            """
            INSERT INTO resumes (session_id, original_filename, candidate_name, extracted_text, upload_status)
            VALUES (?, 'resume.pdf', '候选人', '简历文本', 'uploaded')
            """,
            (session_id,),
        ).lastrowid
        advice_id = conn.execute(
            """
            INSERT INTO archive_advices (session_id, archive_status, candidate_resume_ids_json, advice_json)
            VALUES (?, '候选', ?, ?)
            """,
            (session_id, f"[{resume_id}]", '{"archive_recommendation": "候选"}'),
        ).lastrowid
        feedback_id = conn.execute(
            """
            INSERT INTO feedbacks (resume_id, feedback_type, hr_reason, ai_summary)
            VALUES (?, '认可', '更看重项目证据', '')
            """,
            (resume_id,),
        ).lastrowid
        conn.execute("INSERT INTO feedback_preferences (summary, source_feedback_id) VALUES ('', ?)", (feedback_id,))
        advice_feedback_id = conn.execute(
            """
            INSERT INTO archive_advice_feedbacks (advice_id, feedback_type, hr_reason, preference_summary)
            VALUES (?, '不认可', '学历不能替代技能', '')
            """,
            (advice_id,),
        ).lastrowid
        conn.execute(
            """
            INSERT INTO feedback_preferences (summary, source_feedback_id, source_type, source_advice_feedback_id)
            VALUES ('   ', NULL, 'archive_advice_feedback', ?)
            """,
            (advice_feedback_id,),
        )
        conn.execute("INSERT INTO feedback_preferences (summary) VALUES ('')")
        conn.execute("INSERT INTO feedback_preferences (summary) VALUES ('更看重项目证据')")
        conn.commit()

    preferences = client.get("/api/feedback-preferences").json()

    assert [item["summary"] for item in preferences] == [
        "认可简历反馈：更看重项目证据",
        "不认可归档建议：学历不能替代技能",
        "更看重项目证据",
    ]


def test_feedback_preferences_migration_removes_source_cascade(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "test.db"))
    from app.config import get_settings
    from app.db.connection import connect
    from app.db.schema import init_schema

    get_settings.cache_clear()
    with connect() as conn:
        conn.executescript(
            """
            CREATE TABLE job_descriptions (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              title TEXT NOT NULL,
              education_requirement TEXT NOT NULL,
              experience_requirement TEXT NOT NULL,
              required_skills_json TEXT NOT NULL,
              bonus_skills_json TEXT NOT NULL,
              responsibilities TEXT NOT NULL,
              requirements TEXT NOT NULL,
              is_preset INTEGER NOT NULL DEFAULT 0,
              created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE screening_sessions (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              jd_id INTEGER NOT NULL REFERENCES job_descriptions(id),
              status TEXT NOT NULL DEFAULT 'created',
              weights_json TEXT NOT NULL,
              created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
              updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE resumes (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              session_id INTEGER NOT NULL REFERENCES screening_sessions(id) ON DELETE CASCADE,
              original_filename TEXT NOT NULL,
              candidate_name TEXT NOT NULL,
              extracted_text TEXT NOT NULL,
              upload_status TEXT NOT NULL,
              upload_error TEXT,
              created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE feedbacks (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              resume_id INTEGER NOT NULL REFERENCES resumes(id) ON DELETE CASCADE,
              feedback_type TEXT NOT NULL,
              hr_reason TEXT NOT NULL,
              ai_summary TEXT NOT NULL,
              created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE feedback_preferences (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              summary TEXT NOT NULL,
              source_feedback_id INTEGER REFERENCES feedbacks(id) ON DELETE CASCADE,
              source_type TEXT NOT NULL DEFAULT 'resume_feedback',
              source_advice_feedback_id INTEGER,
              created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            INSERT INTO job_descriptions (
              title, education_requirement, experience_requirement,
              required_skills_json, bonus_skills_json, responsibilities, requirements
            ) VALUES ('测试岗位', '本科', '不限', '["Python"]', '[]', '负责测试', '能开发');
            INSERT INTO screening_sessions (jd_id, weights_json)
            VALUES (1, '{"education": 15, "project": 35, "internship": 20, "skill": 30}');
            INSERT INTO resumes (session_id, original_filename, candidate_name, extracted_text, upload_status)
            VALUES (1, 'resume.pdf', '候选人', '简历文本', 'uploaded');
            INSERT INTO feedbacks (resume_id, feedback_type, hr_reason, ai_summary)
            VALUES (1, '认可', '原因', '迁移前偏好');
            INSERT INTO feedback_preferences (summary, source_feedback_id)
            VALUES ('迁移前偏好', 1);
            """
        )
        init_schema(conn)
        foreign_keys = conn.execute("PRAGMA foreign_key_list(feedback_preferences)").fetchall()
        conn.execute("DELETE FROM resumes WHERE id = 1")
        preferences = conn.execute("SELECT summary, deleted_at FROM feedback_preferences").fetchall()

    assert not any(row["table"] == "feedbacks" for row in foreign_keys)
    assert preferences[0]["summary"] == "迁移前偏好"
    assert preferences[0]["deleted_at"] is None

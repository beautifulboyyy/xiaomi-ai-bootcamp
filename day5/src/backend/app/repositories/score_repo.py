import json
import sqlite3

from app.models.scoring import AIScoreResult


def _row_to_score(row: sqlite3.Row) -> dict:
    return {
        "id": row["id"],
        "resume_id": row["resume_id"],
        "scored_at": row["scored_at"],
        "candidate_name": row["candidate_name"],
        "overall_summary": row["overall_summary"],
        "education_score": row["education_score"],
        "education_summary": row["education_summary"],
        "education_confidence": row["education_confidence"],
        "project_score": row["project_score"],
        "project_summary": row["project_summary"],
        "project_confidence": row["project_confidence"],
        "internship_score": row["internship_score"],
        "internship_summary": row["internship_summary"],
        "internship_confidence": row["internship_confidence"],
        "skill_score": row["skill_score"],
        "skill_summary": row["skill_summary"],
        "skill_confidence": row["skill_confidence"],
        "raw_json": row["raw_json"],
    }


def upsert_score(conn: sqlite3.Connection, resume_id: int, score: AIScoreResult) -> dict:
    conn.execute(
        """
        INSERT INTO scores (
          resume_id, candidate_name, overall_summary,
          education_score, education_summary, education_confidence,
          project_score, project_summary, project_confidence,
          internship_score, internship_summary, internship_confidence,
          skill_score, skill_summary, skill_confidence, raw_json
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(resume_id) DO UPDATE SET
          scored_at = CURRENT_TIMESTAMP,
          candidate_name = excluded.candidate_name,
          overall_summary = excluded.overall_summary,
          education_score = excluded.education_score,
          education_summary = excluded.education_summary,
          education_confidence = excluded.education_confidence,
          project_score = excluded.project_score,
          project_summary = excluded.project_summary,
          project_confidence = excluded.project_confidence,
          internship_score = excluded.internship_score,
          internship_summary = excluded.internship_summary,
          internship_confidence = excluded.internship_confidence,
          skill_score = excluded.skill_score,
          skill_summary = excluded.skill_summary,
          skill_confidence = excluded.skill_confidence,
          raw_json = excluded.raw_json
        """,
        (
            resume_id,
            score.candidate_name,
            score.overall_summary,
            score.学历.score,
            score.学历.summary,
            score.学历.confidence,
            score.项目.score,
            score.项目.summary,
            score.项目.confidence,
            score.实习.score,
            score.实习.summary,
            score.实习.confidence,
            score.技能.score,
            score.技能.summary,
            score.技能.confidence,
            json.dumps(score.model_dump(), ensure_ascii=False),
        ),
    )
    return get_score_by_resume(conn, resume_id)


def get_score_by_resume(conn: sqlite3.Connection, resume_id: int) -> dict | None:
    row = conn.execute("SELECT * FROM scores WHERE resume_id = ?", (resume_id,)).fetchone()
    return _row_to_score(row) if row else None


def list_scores_by_session_and_archive_status(conn: sqlite3.Connection, session_id: int, status: str) -> list[dict]:
    rows = conn.execute(
        """
        SELECT scores.*, archives.status AS archive_status
        FROM scores
        JOIN resumes ON resumes.id = scores.resume_id
        JOIN archives ON archives.resume_id = resumes.id
        WHERE resumes.session_id = ? AND archives.status = ?
        ORDER BY scores.id ASC
        """,
        (session_id, status),
    ).fetchall()
    scores = [_row_to_score(row) for row in rows]
    for score, row in zip(scores, rows, strict=False):
        score["archive_status"] = row["archive_status"]
    return scores


def list_scores_by_resume_ids(conn: sqlite3.Connection, session_id: int, resume_ids: list[int]) -> list[dict]:
    if not resume_ids:
        return []
    placeholders = ",".join("?" for _ in resume_ids)
    rows = conn.execute(
        f"""
        SELECT scores.*, archives.status AS archive_status
        FROM scores
        JOIN resumes ON resumes.id = scores.resume_id
        LEFT JOIN archives ON archives.resume_id = resumes.id
        WHERE resumes.session_id = ? AND resumes.id IN ({placeholders})
        ORDER BY scores.id ASC
        """,
        (session_id, *resume_ids),
    ).fetchall()
    scores = [_row_to_score(row) for row in rows]
    for score, row in zip(scores, rows, strict=False):
        score["archive_status"] = row["archive_status"]
    return scores


def delete_scores_by_session(conn: sqlite3.Connection, session_id: int) -> int:
    cursor = conn.execute(
        """
        DELETE FROM scores
        WHERE resume_id IN (
            SELECT id FROM resumes WHERE session_id = ?
        )
        """,
        (session_id,),
    )
    return cursor.rowcount


def list_scores_by_session(conn: sqlite3.Connection, session_id: int) -> list[dict]:
    rows = conn.execute(
        """
        SELECT scores.*, archives.status AS archive_status
        FROM scores
        JOIN resumes ON resumes.id = scores.resume_id
        LEFT JOIN archives ON archives.resume_id = resumes.id
        WHERE resumes.session_id = ?
        ORDER BY scores.id ASC
        """,
        (session_id,),
    ).fetchall()
    scores = [_row_to_score(row) for row in rows]
    for score, row in zip(scores, rows, strict=False):
        score["archive_status"] = row["archive_status"]
    return scores

import json
import sqlite3

from app.models.domain import JDCreate


def _row_to_jd(row: sqlite3.Row) -> dict:
    return {
        "id": row["id"],
        "title": row["title"],
        "education_requirement": row["education_requirement"],
        "experience_requirement": row["experience_requirement"],
        "required_skills": json.loads(row["required_skills_json"]),
        "bonus_skills": json.loads(row["bonus_skills_json"]),
        "responsibilities": row["responsibilities"],
        "requirements": row["requirements"],
        "is_preset": bool(row["is_preset"]),
    }


def list_jds(conn: sqlite3.Connection) -> list[dict]:
    rows = conn.execute(
        """
        SELECT * FROM job_descriptions
        WHERE deleted_at IS NULL
        ORDER BY is_preset DESC, id ASC
        """
    ).fetchall()
    return [_row_to_jd(row) for row in rows]


def get_jd(conn: sqlite3.Connection, jd_id: int) -> dict | None:
    row = conn.execute("SELECT * FROM job_descriptions WHERE id = ?", (jd_id,)).fetchone()
    return _row_to_jd(row) if row else None


def create_jd(conn: sqlite3.Connection, payload: JDCreate) -> dict:
    cursor = conn.execute(
        """
        INSERT INTO job_descriptions (
          title, education_requirement, experience_requirement,
          required_skills_json, bonus_skills_json, responsibilities,
          requirements, is_preset
        ) VALUES (?, ?, ?, ?, ?, ?, ?, 0)
        """,
        (
            payload.title,
            payload.education_requirement,
            payload.experience_requirement,
            json.dumps(payload.required_skills, ensure_ascii=False),
            json.dumps(payload.bonus_skills, ensure_ascii=False),
            payload.responsibilities,
            payload.requirements,
        ),
    )
    return get_jd(conn, cursor.lastrowid)


def soft_delete_jd(conn: sqlite3.Connection, jd_id: int) -> dict:
    jd = get_jd(conn, jd_id)
    if not jd:
        raise ValueError("JD not found")
    if jd["is_preset"]:
        raise ValueError("Preset JD cannot be deleted")
    conn.execute("UPDATE job_descriptions SET deleted_at = CURRENT_TIMESTAMP WHERE id = ?", (jd_id,))
    return {"id": jd_id, "deleted": True}

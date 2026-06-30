import json
import sqlite3


def _row_to_advice(row: sqlite3.Row) -> dict:
    return {
        "id": row["id"],
        "session_id": row["session_id"],
        "archive_status": row["archive_status"],
        "resume_ids": json.loads(row["candidate_resume_ids_json"]),
        "advice_json": json.loads(row["advice_json"]),
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


def get_advice(conn: sqlite3.Connection, session_id: int, archive_status: str, resume_ids: list[int]) -> dict | None:
    key = json.dumps(sorted(resume_ids))
    row = conn.execute(
        """
        SELECT * FROM archive_advices
        WHERE session_id = ? AND archive_status = ? AND candidate_resume_ids_json = ?
        ORDER BY updated_at DESC, id DESC
        LIMIT 1
        """,
        (session_id, archive_status, key),
    ).fetchone()
    return _row_to_advice(row) if row else None


def upsert_advice(conn: sqlite3.Connection, session_id: int, archive_status: str, resume_ids: list[int], advice_json: dict) -> dict:
    key = json.dumps(sorted(resume_ids))
    existing = get_advice(conn, session_id, archive_status, resume_ids)
    if existing:
        conn.execute(
            "UPDATE archive_advices SET advice_json = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (json.dumps(advice_json, ensure_ascii=False), existing["id"]),
        )
        return get_by_id(conn, existing["id"])
    cursor = conn.execute(
        """
        INSERT INTO archive_advices (session_id, archive_status, candidate_resume_ids_json, advice_json)
        VALUES (?, ?, ?, ?)
        """,
        (session_id, archive_status, key, json.dumps(advice_json, ensure_ascii=False)),
    )
    return get_by_id(conn, cursor.lastrowid)


def get_by_id(conn: sqlite3.Connection, advice_id: int) -> dict | None:
    row = conn.execute("SELECT * FROM archive_advices WHERE id = ?", (advice_id,)).fetchone()
    return _row_to_advice(row) if row else None


def create_feedback(conn: sqlite3.Connection, advice_id: int, feedback_type: str, hr_reason: str, preference_summary: str) -> dict:
    cursor = conn.execute(
        """
        INSERT INTO archive_advice_feedbacks (advice_id, feedback_type, hr_reason, preference_summary)
        VALUES (?, ?, ?, ?)
        """,
        (advice_id, feedback_type, hr_reason, preference_summary),
    )
    conn.execute(
        """
        INSERT INTO feedback_preferences (summary, source_feedback_id, source_type, source_advice_feedback_id)
        VALUES (?, NULL, 'archive_advice_feedback', ?)
        """,
        (preference_summary, cursor.lastrowid),
    )
    return {
        "id": cursor.lastrowid,
        "advice_id": advice_id,
        "feedback_type": feedback_type,
        "hr_reason": hr_reason,
        "preference_summary": preference_summary,
    }

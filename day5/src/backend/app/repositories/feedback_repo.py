VALID_FEEDBACK_TYPES = {"认可", "不认可"}


def _display_summary(row) -> str:
    summary = (row["summary"] or "").strip()
    if summary:
        return summary
    if row["source_type"] == "archive_advice_feedback" and row["advice_feedback_type"] and row["advice_hr_reason"]:
        return f"{row['advice_feedback_type']}归档建议：{row['advice_hr_reason'].strip()}"
    if row["resume_feedback_type"] and row["resume_hr_reason"]:
        return f"{row['resume_feedback_type']}简历反馈：{row['resume_hr_reason'].strip()}"
    return ""


def create_feedback(conn, resume_id: int, feedback_type: str, hr_reason: str, ai_summary: str) -> dict:
    if feedback_type not in VALID_FEEDBACK_TYPES:
        raise ValueError("Invalid feedback type")
    cursor = conn.execute(
        """
        INSERT INTO feedbacks (resume_id, feedback_type, hr_reason, ai_summary)
        VALUES (?, ?, ?, ?)
        """,
        (resume_id, feedback_type, hr_reason, ai_summary),
    )
    return {
        "id": cursor.lastrowid,
        "resume_id": resume_id,
        "feedback_type": feedback_type,
        "hr_reason": hr_reason,
        "ai_summary": ai_summary,
    }


def add_preference(conn, feedback_id: int | None, summary: str) -> dict:
    cursor = conn.execute(
        """
        INSERT INTO feedback_preferences (summary, source_feedback_id)
        VALUES (?, ?)
        """,
        (summary, feedback_id),
    )
    return {"id": cursor.lastrowid, "summary": summary, "source_feedback_id": feedback_id}


def list_preferences(conn) -> list[dict]:
    rows = conn.execute(
        """
        SELECT fp.id, fp.summary, fp.source_feedback_id, fp.source_type,
               fp.source_advice_feedback_id, fp.deleted_at, fp.created_at,
               f.feedback_type AS resume_feedback_type,
               f.hr_reason AS resume_hr_reason,
               aaf.feedback_type AS advice_feedback_type,
               aaf.hr_reason AS advice_hr_reason
        FROM feedback_preferences fp
        LEFT JOIN feedbacks f ON f.id = fp.source_feedback_id
        LEFT JOIN archive_advice_feedbacks aaf ON aaf.id = fp.source_advice_feedback_id
        WHERE fp.deleted_at IS NULL
        ORDER BY fp.created_at ASC, fp.id ASC
        """
    ).fetchall()
    preferences = [
        {
            "id": row["id"],
            "summary": _display_summary(row),
            "source_feedback_id": row["source_feedback_id"],
            "source_type": row["source_type"],
            "source_advice_feedback_id": row["source_advice_feedback_id"],
            "deleted_at": row["deleted_at"],
            "created_at": row["created_at"],
        }
        for row in rows
    ]
    return [item for item in preferences if item["summary"]]


def enforce_preference_limit(conn, limit: int = 10) -> None:
    conn.execute(
        """
        DELETE FROM feedback_preferences
        WHERE deleted_at IS NULL
          AND id NOT IN (
          SELECT id FROM feedback_preferences
          WHERE deleted_at IS NULL
          ORDER BY created_at DESC, id DESC LIMIT ?
        )
        """,
        (limit,),
    )


def soft_delete_preference(conn, preference_id: int) -> dict | None:
    cursor = conn.execute(
        """
        UPDATE feedback_preferences
        SET deleted_at = CURRENT_TIMESTAMP
        WHERE id = ? AND deleted_at IS NULL
        """,
        (preference_id,),
    )
    if cursor.rowcount == 0:
        return None
    return {"id": preference_id, "deleted": True}

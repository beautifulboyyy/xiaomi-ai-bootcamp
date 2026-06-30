VALID_ARCHIVE_STATUSES = {"候选", "淘汰", "待定"}


def delete_archives_by_session(conn, session_id: int) -> int:
    cursor = conn.execute(
        """
        DELETE FROM archives
        WHERE resume_id IN (
            SELECT id FROM resumes WHERE session_id = ?
        )
        """,
        (session_id,),
    )
    return cursor.rowcount


def set_archive_status(conn, resume_id: int, status: str) -> dict:
    if status not in VALID_ARCHIVE_STATUSES:
        raise ValueError("Invalid archive status")
    conn.execute(
        """
        INSERT INTO archives (resume_id, status, updated_at)
        VALUES (?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(resume_id) DO UPDATE SET status = excluded.status, updated_at = CURRENT_TIMESTAMP
        """,
        (resume_id, status),
    )
    return {"resume_id": resume_id, "status": status}

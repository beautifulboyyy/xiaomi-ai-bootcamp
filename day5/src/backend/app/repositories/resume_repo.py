import sqlite3


def _row_to_resume(row: sqlite3.Row) -> dict:
    return {
        "id": row["id"],
        "session_id": row["session_id"],
        "original_filename": row["original_filename"],
        "candidate_name": row["candidate_name"],
        "extracted_text": row["extracted_text"],
        "upload_status": row["upload_status"],
        "upload_error": row["upload_error"],
        "file_path": row["file_path"] if "file_path" in row.keys() else None,
        "created_at": row["created_at"],
    }


def create_resume(
    conn: sqlite3.Connection,
    session_id: int,
    original_filename: str,
    candidate_name: str,
    extracted_text: str,
    file_path: str | None = None,
) -> dict:
    cursor = conn.execute(
        """
        INSERT INTO resumes (session_id, original_filename, candidate_name, extracted_text, upload_status, file_path)
        VALUES (?, ?, ?, ?, 'uploaded', ?)
        """,
        (session_id, original_filename, candidate_name, extracted_text, file_path),
    )
    return get_resume(conn, cursor.lastrowid)


def get_resume(conn: sqlite3.Connection, resume_id: int) -> dict | None:
    row = conn.execute("SELECT * FROM resumes WHERE id = ?", (resume_id,)).fetchone()
    return _row_to_resume(row) if row else None


def list_resumes_by_session(conn: sqlite3.Connection, session_id: int) -> list[dict]:
    rows = conn.execute("SELECT * FROM resumes WHERE session_id = ? ORDER BY id ASC", (session_id,)).fetchall()
    return [_row_to_resume(row) for row in rows]


def delete_resumes_by_session(conn: sqlite3.Connection, session_id: int) -> int:
    cursor = conn.execute(
        "DELETE FROM resumes WHERE session_id = ?",
        (session_id,),
    )
    return cursor.rowcount


def list_unscored_resumes_by_session(conn: sqlite3.Connection, session_id: int) -> list[dict]:
    rows = conn.execute(
        """
        SELECT resumes.*
        FROM resumes
        LEFT JOIN scores ON scores.resume_id = resumes.id
        WHERE resumes.session_id = ? AND scores.id IS NULL
        ORDER BY resumes.id ASC
        """,
        (session_id,),
    ).fetchall()
    return [_row_to_resume(row) for row in rows]

import json
import sqlite3

from app.models.domain import DEFAULT_WEIGHTS


def _row_to_session(row: sqlite3.Row) -> dict:
    return {
        "id": row["id"],
        "jd_id": row["jd_id"],
        "status": row["status"],
        "weights": json.loads(row["weights_json"]),
    }


def create_session(conn: sqlite3.Connection, jd_id: int) -> dict:
    cursor = conn.execute(
        """
        INSERT INTO screening_sessions (jd_id, weights_json)
        VALUES (?, ?)
        """,
        (jd_id, json.dumps(DEFAULT_WEIGHTS, ensure_ascii=False)),
    )
    return get_session(conn, cursor.lastrowid)


def get_session(conn: sqlite3.Connection, session_id: int) -> dict | None:
    row = conn.execute("SELECT * FROM screening_sessions WHERE id = ?", (session_id,)).fetchone()
    return _row_to_session(row) if row else None


def list_sessions_by_jd(conn: sqlite3.Connection, jd_id: int) -> list[dict]:
    rows = conn.execute(
        "SELECT * FROM screening_sessions WHERE jd_id = ? ORDER BY id DESC",
        (jd_id,),
    ).fetchall()
    return [_row_to_session(row) for row in rows]


def update_weights(conn: sqlite3.Connection, session_id: int, weights: dict[str, int]) -> dict | None:
    conn.execute(
        """
        UPDATE screening_sessions
        SET weights_json = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
        """,
        (json.dumps(weights, ensure_ascii=False), session_id),
    )
    return get_session(conn, session_id)

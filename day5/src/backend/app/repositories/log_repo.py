import json


def create_log(conn, event_type: str, payload: dict, session_id: int | None = None, resume_id: int | None = None) -> None:
    conn.execute(
        """
        INSERT INTO operation_logs (session_id, resume_id, event_type, payload_json)
        VALUES (?, ?, ?, ?)
        """,
        (session_id, resume_id, event_type, json.dumps(payload, ensure_ascii=False)),
    )

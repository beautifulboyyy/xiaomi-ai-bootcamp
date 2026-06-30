import sqlite3


def _ensure_column(conn: sqlite3.Connection, table: str, column: str, definition: str) -> None:
    columns = {row["name"] for row in conn.execute(f"PRAGMA table_info({table})").fetchall()}
    if column not in columns:
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")


def _make_feedback_preferences_global(conn: sqlite3.Connection) -> None:
    columns = {row["name"] for row in conn.execute("PRAGMA table_info(feedback_preferences)").fetchall()}
    foreign_keys = conn.execute("PRAGMA foreign_key_list(feedback_preferences)").fetchall()
    has_source_feedback_fk = any(row["table"] == "feedbacks" for row in foreign_keys)
    if "deleted_at" in columns and not has_source_feedback_fk:
        return

    source_type_expr = "source_type" if "source_type" in columns else "'resume_feedback'"
    advice_id_expr = "source_advice_feedback_id" if "source_advice_feedback_id" in columns else "NULL"
    deleted_at_expr = "deleted_at" if "deleted_at" in columns else "NULL"

    conn.executescript(
        f"""
        PRAGMA foreign_keys = OFF;
        CREATE TABLE IF NOT EXISTS feedback_preferences_new (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          summary TEXT NOT NULL,
          source_feedback_id INTEGER,
          source_type TEXT NOT NULL DEFAULT 'resume_feedback',
          source_advice_feedback_id INTEGER,
          deleted_at TEXT,
          created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        INSERT INTO feedback_preferences_new (
          id, summary, source_feedback_id, source_type, source_advice_feedback_id, deleted_at, created_at
        )
        SELECT
          id, summary, source_feedback_id, {source_type_expr}, {advice_id_expr}, {deleted_at_expr}, created_at
        FROM feedback_preferences;
        DROP TABLE feedback_preferences;
        ALTER TABLE feedback_preferences_new RENAME TO feedback_preferences;
        PRAGMA foreign_keys = ON;
        """
    )


def init_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS job_descriptions (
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

        CREATE TABLE IF NOT EXISTS screening_sessions (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          jd_id INTEGER NOT NULL REFERENCES job_descriptions(id),
          status TEXT NOT NULL DEFAULT 'created',
          weights_json TEXT NOT NULL,
          created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
          updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS resumes (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          session_id INTEGER NOT NULL REFERENCES screening_sessions(id) ON DELETE CASCADE,
          original_filename TEXT NOT NULL,
          candidate_name TEXT NOT NULL,
          extracted_text TEXT NOT NULL,
          upload_status TEXT NOT NULL,
          upload_error TEXT,
          created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS scores (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          resume_id INTEGER NOT NULL UNIQUE REFERENCES resumes(id) ON DELETE CASCADE,
          scored_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
          candidate_name TEXT NOT NULL,
          overall_summary TEXT NOT NULL,
          education_score INTEGER NOT NULL,
          education_summary TEXT NOT NULL,
          education_confidence TEXT NOT NULL,
          project_score INTEGER NOT NULL,
          project_summary TEXT NOT NULL,
          project_confidence TEXT NOT NULL,
          internship_score INTEGER NOT NULL,
          internship_summary TEXT NOT NULL,
          internship_confidence TEXT NOT NULL,
          skill_score INTEGER NOT NULL,
          skill_summary TEXT NOT NULL,
          skill_confidence TEXT NOT NULL,
          raw_json TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS archives (
          resume_id INTEGER PRIMARY KEY REFERENCES resumes(id) ON DELETE CASCADE,
          status TEXT NOT NULL,
          updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS feedbacks (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          resume_id INTEGER NOT NULL REFERENCES resumes(id) ON DELETE CASCADE,
          feedback_type TEXT NOT NULL,
          hr_reason TEXT NOT NULL,
          ai_summary TEXT NOT NULL,
          created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS feedback_preferences (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          summary TEXT NOT NULL,
          source_feedback_id INTEGER,
          source_type TEXT NOT NULL DEFAULT 'resume_feedback',
          source_advice_feedback_id INTEGER,
          deleted_at TEXT,
          created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS archive_advices (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          session_id INTEGER NOT NULL REFERENCES screening_sessions(id) ON DELETE CASCADE,
          archive_status TEXT NOT NULL,
          candidate_resume_ids_json TEXT NOT NULL,
          advice_json TEXT NOT NULL,
          created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
          updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS archive_advice_feedbacks (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          advice_id INTEGER NOT NULL REFERENCES archive_advices(id) ON DELETE CASCADE,
          feedback_type TEXT NOT NULL,
          hr_reason TEXT NOT NULL,
          preference_summary TEXT NOT NULL,
          created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS operation_logs (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          session_id INTEGER,
          resume_id INTEGER,
          event_type TEXT NOT NULL,
          payload_json TEXT NOT NULL,
          created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        """
    )
    _make_feedback_preferences_global(conn)
    _ensure_column(conn, "job_descriptions", "deleted_at", "TEXT")
    _ensure_column(conn, "feedback_preferences", "source_type", "TEXT NOT NULL DEFAULT 'resume_feedback'")
    _ensure_column(conn, "feedback_preferences", "source_advice_feedback_id", "INTEGER")
    _ensure_column(conn, "feedback_preferences", "deleted_at", "TEXT")
    _ensure_column(conn, "resumes", "file_path", "TEXT")

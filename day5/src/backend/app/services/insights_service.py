"""聚合反馈洞察数据的服务层"""
import json
import sqlite3

from app.repositories import feedback_repo


def _safe_avg(values: list[int]) -> float:
    if not values:
        return 0
    return round(sum(values) / len(values), 1)


def build_insights(conn: sqlite3.Connection, session_id: int) -> dict:
    """聚合 session 的评分统计、反馈历史、偏好时间线、归档建议反馈"""

    # ── session + JD ──
    session_row = conn.execute(
        """
        SELECT s.*, jd.title AS jd_title
        FROM screening_sessions s
        JOIN job_descriptions jd ON jd.id = s.jd_id
        WHERE s.id = ?
        """,
        (session_id,),
    ).fetchone()
    if not session_row:
        raise ValueError("Session not found")

    session = {
        "id": session_row["id"],
        "jd_title": session_row["jd_title"],
        "status": session_row["status"],
        "weights": json.loads(session_row["weights_json"]),
    }

    # ── 评分统计 ──
    score_rows = conn.execute(
        """
        SELECT s.*, r.candidate_name
        FROM scores s
        JOIN resumes r ON r.id = s.resume_id
        WHERE r.session_id = ?
        """,
        (session_id,),
    ).fetchall()

    total_resumes = conn.execute(
        "SELECT COUNT(*) AS cnt FROM resumes WHERE session_id = ?", (session_id,)
    ).fetchone()["cnt"]

    scored_count = len(score_rows)
    unscored_count = total_resumes - scored_count

    edu_scores = [r["education_score"] for r in score_rows]
    proj_scores = [r["project_score"] for r in score_rows]
    intern_scores = [r["internship_score"] for r in score_rows]
    skill_scores = [r["skill_score"] for r in score_rows]

    overall_scores = []
    for r in score_rows:
        w = session["weights"]
        overall = round(
            (r["education_score"] * w["education"]
             + r["project_score"] * w["project"]
             + r["internship_score"] * w["internship"]
             + r["skill_score"] * w["skill"]) / 100, 1
        )
        overall_scores.append(overall)

    distribution = {"0-3": 0, "4-6": 0, "7-8": 0, "9-10": 0}
    for s in overall_scores:
        if s <= 3:
            distribution["0-3"] += 1
        elif s <= 6:
            distribution["4-6"] += 1
        elif s <= 8:
            distribution["7-8"] += 1
        else:
            distribution["9-10"] += 1

    scoring_stats = {
        "total_resumes": total_resumes,
        "scored_count": scored_count,
        "unscored_count": unscored_count,
        "dimension_averages": {
            "education": _safe_avg(edu_scores),
            "project": _safe_avg(proj_scores),
            "internship": _safe_avg(intern_scores),
            "skill": _safe_avg(skill_scores),
        },
        "overall_distribution": distribution,
    }

    # ── 简历反馈历史 ──
    fb_rows = conn.execute(
        """
        SELECT f.id, f.feedback_type, f.hr_reason, f.ai_summary, f.created_at,
               r.id AS resume_id, r.candidate_name
        FROM feedbacks f
        JOIN resumes r ON r.id = f.resume_id
        WHERE r.session_id = ?
        ORDER BY f.created_at DESC
        """,
        (session_id,),
    ).fetchall()

    feedback_history = [
        {
            "id": row["id"],
            "type": "resume_feedback",
            "candidate_name": row["candidate_name"],
            "resume_id": row["resume_id"],
            "feedback_type": row["feedback_type"],
            "hr_reason": row["hr_reason"],
            "ai_summary": row["ai_summary"],
            "created_at": row["created_at"],
        }
        for row in fb_rows
    ]

    # ── AI 偏好时间线 ──
    pref_rows = feedback_repo.list_preferences(conn)

    preferences_timeline = [
        {
            "id": item["id"],
            "summary": item["summary"],
            "source_type": item["source_type"],
            "source_feedback_id": item["source_feedback_id"],
            "source_advice_feedback_id": item["source_advice_feedback_id"],
            "created_at": item["created_at"],
        }
        for item in pref_rows
    ]

    # ── 归档建议反馈历史 ──
    adv_fb_rows = conn.execute(
        """
        SELECT aaf.id, aaf.feedback_type, aaf.hr_reason, aaf.preference_summary, aaf.created_at,
               aa.id AS advice_id, aa.archive_status, aa.candidate_resume_ids_json,
               aa.advice_json
        FROM archive_advice_feedbacks aaf
        JOIN archive_advices aa ON aa.id = aaf.advice_id
        WHERE aa.session_id = ?
        ORDER BY aaf.created_at DESC
        """,
        (session_id,),
    ).fetchall()

    advice_feedback_history = []
    for row in adv_fb_rows:
        resume_ids = json.loads(row["candidate_resume_ids_json"])
        # 获取候选人名字
        if resume_ids:
            placeholders = ",".join("?" for _ in resume_ids)
            name_rows = conn.execute(
                f"SELECT id, candidate_name FROM resumes WHERE id IN ({placeholders})",
                resume_ids,
            ).fetchall()
            name_map = {r["id"]: r["candidate_name"] for r in name_rows}
            candidate_names = [name_map.get(rid, f"ID:{rid}") for rid in resume_ids]
        else:
            candidate_names = []

        advice_json = json.loads(row["advice_json"]) if isinstance(row["advice_json"], str) else row["advice_json"]
        advice_feedback_history.append({
            "id": row["id"],
            "advice_id": row["advice_id"],
            "archive_status": row["archive_status"],
            "candidate_names": candidate_names,
            "feedback_type": row["feedback_type"],
            "hr_reason": row["hr_reason"],
            "preference_summary": row["preference_summary"],
            "ai_recommendation": advice_json.get("archive_recommendation", ""),
            "created_at": row["created_at"],
        })

    return {
        "session": session,
        "scoring_stats": scoring_stats,
        "feedback_history": feedback_history,
        "preferences_timeline": preferences_timeline,
        "advice_feedback_history": advice_feedback_history,
        "weights_snapshot": session["weights"],
    }

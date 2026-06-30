import json

from app.repositories import archive_advice_repo, feedback_repo, jd_repo, score_repo, session_repo


def _build_context(jd: dict, scores: list[dict], archive_status: str, preferences: list[str]) -> str:
    candidate_lines = []
    for score in scores:
        candidate_lines.append(
            json.dumps(
                {
                    "resume_id": score["resume_id"],
                    "candidate_name": score["candidate_name"],
                    "overall_summary": score["overall_summary"],
                    "education": [score["education_score"], score["education_summary"], score["education_confidence"]],
                    "project": [score["project_score"], score["project_summary"], score["project_confidence"]],
                    "internship": [score["internship_score"], score["internship_summary"], score["internship_confidence"]],
                    "skill": [score["skill_score"], score["skill_summary"], score["skill_confidence"]],
                    "raw_json": score["raw_json"],
                },
                ensure_ascii=False,
            )
        )
    return (
        f"归档状态：{archive_status}\n"
        f"JD：{json.dumps(jd, ensure_ascii=False)}\n"
        f"历史 HR 偏好：{json.dumps(preferences, ensure_ascii=False)}\n"
        f"候选人评分 JSON：\n" + "\n".join(candidate_lines)
    )


async def generate_archive_advice(conn, ai_service, session_id: int, archive_status: str, resume_ids: list[int]) -> dict:
    session = session_repo.get_session(conn, session_id)
    if not session:
        raise ValueError("Session not found")
    jd = jd_repo.get_jd(conn, session["jd_id"])
    scores = score_repo.list_scores_by_resume_ids(conn, session_id, resume_ids)
    if len(scores) != len(set(resume_ids)):
        raise ValueError("All selected resumes must be scored in this session")
    preferences = [item["summary"] for item in feedback_repo.list_preferences(conn)]
    advice_json = await ai_service.generate_archive_advice(_build_context(jd, scores, archive_status, preferences))
    return archive_advice_repo.upsert_advice(conn, session_id, archive_status, resume_ids, advice_json)

from app.repositories import feedback_repo, score_repo


def build_feedback_context(score: dict) -> str:
    return (
        f"候选人：{score['candidate_name']}\n"
        f"整体建议：{score['overall_summary']}\n"
        f"学历：{score['education_score']}分，{score['education_summary']}\n"
        f"项目：{score['project_score']}分，{score['project_summary']}\n"
        f"实习：{score['internship_score']}分，{score['internship_summary']}\n"
        f"技能：{score['skill_score']}分，{score['skill_summary']}"
    )


def build_feedback_fallback(feedback_type: str, hr_reason: str) -> str:
    return f"{feedback_type}简历反馈：{hr_reason.strip()}"


async def submit_feedback(conn, ai_service, resume_id: int, feedback_type: str, hr_reason: str) -> dict:
    if feedback_type not in {"认可", "不认可"}:
        raise ValueError("Invalid feedback type")
    score = score_repo.get_score_by_resume(conn, resume_id)
    if not score:
        raise ValueError("Cannot submit feedback before scoring")
    context = build_feedback_context(score)
    summary = (await ai_service.summarize_feedback(context, feedback_type, hr_reason)).strip()
    if not summary:
        summary = build_feedback_fallback(feedback_type, hr_reason)
    feedback = feedback_repo.create_feedback(conn, resume_id, feedback_type, hr_reason, summary)
    feedback_repo.add_preference(conn, feedback["id"], summary)
    feedback_repo.enforce_preference_limit(conn)
    return feedback

import asyncio
import logging
import random
from email.utils import parsedate_to_datetime
from time import time

from app.config import get_settings
from app.repositories import jd_repo, resume_repo, score_repo
from app.services.ranking_service import rank_scores

logger = logging.getLogger(__name__)
_GLOBAL_AI_SEMAPHORE: asyncio.Semaphore | None = None
_GLOBAL_AI_CONCURRENCY: int | None = None
MAX_RETRY_WAIT_SECONDS = 15


def build_jd_text(jd: dict) -> str:
    return (
        f"岗位：{jd['title']}\n"
        f"学历要求：{jd['education_requirement']}\n"
        f"经验要求：{jd['experience_requirement']}\n"
        f"必备技能：{', '.join(jd['required_skills'])}\n"
        f"加分技能：{', '.join(jd['bonus_skills'])}\n"
        f"职责：{jd['responsibilities']}\n"
        f"要求：{jd['requirements']}"
    )


async def score_with_retries(ai_service, jd_text, resume_text, preferences, max_retries, validation_retries):
    attempts = max_retries + validation_retries + 1
    for attempt in range(attempts):
        try:
            return await ai_service.score_resume(jd_text, resume_text, preferences)
        except Exception as exc:
            if attempt == attempts - 1:
                raise
            wait = retry_wait_seconds(exc, attempt)
            await asyncio.sleep(wait)


def get_global_ai_semaphore(concurrency: int) -> asyncio.Semaphore:
    global _GLOBAL_AI_CONCURRENCY, _GLOBAL_AI_SEMAPHORE

    if _GLOBAL_AI_SEMAPHORE is None or _GLOBAL_AI_CONCURRENCY != concurrency:
        _GLOBAL_AI_CONCURRENCY = concurrency
        _GLOBAL_AI_SEMAPHORE = asyncio.Semaphore(concurrency)
    return _GLOBAL_AI_SEMAPHORE


def retry_wait_seconds(exc: Exception, attempt: int) -> float:
    retry_after = retry_after_seconds(exc)
    if retry_after is not None:
        return min(retry_after, MAX_RETRY_WAIT_SECONDS)
    backoff = min(2 ** (attempt + 1), MAX_RETRY_WAIT_SECONDS)
    return backoff + random.uniform(0, 0.5)


def retry_after_seconds(exc: Exception) -> float | None:
    response = getattr(exc, "response", None)
    headers = getattr(response, "headers", None)
    if not headers:
        return None

    retry_after = headers.get("retry-after") or headers.get("Retry-After")
    if not retry_after:
        return None

    try:
        return max(float(retry_after), 0)
    except ValueError:
        try:
            retry_at = parsedate_to_datetime(retry_after)
        except (TypeError, ValueError):
            return None
        return max(retry_at.timestamp() - time(), 0)


async def score_session_stream(conn, session_id: int, ai_service):
    from app.repositories import session_repo

    try:
        from app.repositories import feedback_repo
    except ImportError:
        feedback_repo = None

    settings = get_settings()
    session = session_repo.get_session(conn, session_id)
    if not session:
        yield {"event": "score_failed", "data": {"error": "Session not found"}}
        return

    jd = jd_repo.get_jd(conn, session["jd_id"])
    resumes = resume_repo.list_unscored_resumes_by_session(conn, session_id)
    total = len(resumes)
    completed = 0
    failed = 0
    jd_text = build_jd_text(jd)
    preference_rows = feedback_repo.list_preferences(conn) if feedback_repo and hasattr(feedback_repo, "list_preferences") else []
    preferences = [item["summary"] for item in preference_rows]
    yield {"event": "started", "data": {"total": total}}

    semaphore = get_global_ai_semaphore(settings.ai_concurrency)

    async def score_one(resume: dict) -> dict:
        async with semaphore:
            try:
                score = await score_with_retries(
                    ai_service,
                    jd_text,
                    resume["extracted_text"],
                    preferences,
                    settings.ai_max_retries,
                    settings.ai_validation_retries,
                )
                return {"resume": resume, "score": score, "error": None}
            except Exception as exc:
                logger.error(f"评分失败 - 简历ID: {resume['id']}, 文件名: {resume['original_filename']}, 错误: {exc}")
                return {"resume": resume, "score": None, "error": str(exc)}

    tasks = [score_one(resume) for resume in resumes]
    for task in asyncio.as_completed(tasks):
        result = await task
        resume = result["resume"]
        if result["error"]:
            failed += 1
            progress = {"total": total, "completed": completed, "failed": failed}
            yield {
                "event": "score_failed",
                "data": {"resume": resume, "error": result["error"], "progress": progress},
            }
            yield {"event": "progress", "data": progress}
            continue

        score = score_repo.upsert_score(conn, resume["id"], result["score"])
        conn.commit()
        completed += 1
        scores = score_repo.list_scores_by_session(conn, session_id)
        ranking = rank_scores(scores, session["weights"], "overall")
        progress = {"total": total, "completed": completed, "failed": failed}
        yield {
            "event": "score_completed",
            "data": {"resume": resume, "score": score, "ranking": ranking, "progress": progress},
        }
        yield {"event": "progress", "data": progress}

    final_scores = score_repo.list_scores_by_session(conn, session_id)
    final_ranking = rank_scores(final_scores, session["weights"], "overall")
    yield {"event": "completed", "data": {"ranking": final_ranking}}

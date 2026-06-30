from sqlite3 import Connection

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.config import get_settings
from app.db.connection import get_connection
from app.models.domain import ArchiveStatus, FeedbackType
from app.repositories import archive_advice_repo, feedback_repo
from app.services.ai_service import AIService
from app.services.archive_advice_service import generate_archive_advice

router = APIRouter(tags=["archive-advice"])


def get_ai_service() -> AIService:
    return AIService(get_settings())


def build_advice_feedback_fallback(feedback_type: FeedbackType, hr_reason: str) -> str:
    return f"{feedback_type}归档建议：{hr_reason.strip()}"


class ArchiveAdviceCreate(BaseModel):
    archive_status: ArchiveStatus
    resume_ids: list[int] = Field(min_length=1, max_length=3)


class AdviceFeedbackCreate(BaseModel):
    feedback_type: FeedbackType
    hr_reason: str = Field(min_length=1)


@router.get("/api/sessions/{session_id}/archive/advice")
def get_archive_advice(session_id: int, status: ArchiveStatus, resume_ids: str, conn: Connection = Depends(get_connection)) -> dict:
    ids = [int(item) for item in resume_ids.split(",") if item.strip()]
    advice = archive_advice_repo.get_advice(conn, session_id, status, ids)
    if not advice:
        raise HTTPException(status_code=404, detail="Archive advice not found")
    return advice


@router.post("/api/sessions/{session_id}/archive/advice")
async def create_archive_advice(
    session_id: int,
    payload: ArchiveAdviceCreate,
    conn: Connection = Depends(get_connection),
    ai_service=Depends(get_ai_service),
) -> dict:
    try:
        return await generate_archive_advice(conn, ai_service, session_id, payload.archive_status, payload.resume_ids)
    except ValueError as exc:
        status_code = 404 if str(exc) == "Session not found" else 400
        raise HTTPException(status_code=status_code, detail=str(exc)) from exc


@router.post("/api/archive-advices/{advice_id}/feedback")
async def create_archive_advice_feedback(
    advice_id: int,
    payload: AdviceFeedbackCreate,
    conn: Connection = Depends(get_connection),
    ai_service=Depends(get_ai_service),
) -> dict:
    advice = archive_advice_repo.get_by_id(conn, advice_id)
    if not advice:
        raise HTTPException(status_code=404, detail="Archive advice not found")
    summary = (await ai_service.summarize_advice_feedback(advice["advice_json"], payload.feedback_type, payload.hr_reason)).strip()
    if not summary:
        summary = build_advice_feedback_fallback(payload.feedback_type, payload.hr_reason)
    feedback = archive_advice_repo.create_feedback(conn, advice_id, payload.feedback_type, payload.hr_reason, summary)
    feedback_repo.enforce_preference_limit(conn)
    return feedback

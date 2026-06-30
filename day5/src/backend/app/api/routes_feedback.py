from sqlite3 import Connection

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.config import get_settings
from app.db.connection import get_connection
from app.repositories import feedback_repo, log_repo
from app.services.ai_service import AIService
from app.services.feedback_service import submit_feedback

router = APIRouter(tags=["feedback"])


class FeedbackCreate(BaseModel):
    feedback_type: str
    hr_reason: str = Field(min_length=1)


@router.post("/api/resumes/{resume_id}/feedback")
async def create_feedback(resume_id: int, payload: FeedbackCreate, conn: Connection = Depends(get_connection)) -> dict:
    try:
        feedback = await submit_feedback(
            conn,
            AIService(get_settings()),
            resume_id,
            payload.feedback_type,
            payload.hr_reason,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    log_repo.create_log(conn, "feedback_submitted", feedback, resume_id=resume_id)
    return feedback


@router.get("/api/feedback-preferences")
def list_feedback_preferences(conn: Connection = Depends(get_connection)) -> list[dict]:
    return feedback_repo.list_preferences(conn)


@router.delete("/api/feedback-preferences/{preference_id}")
def delete_feedback_preference(preference_id: int, conn: Connection = Depends(get_connection)) -> dict:
    result = feedback_repo.soft_delete_preference(conn, preference_id)
    if not result:
        raise HTTPException(status_code=404, detail="Feedback preference not found")
    return result

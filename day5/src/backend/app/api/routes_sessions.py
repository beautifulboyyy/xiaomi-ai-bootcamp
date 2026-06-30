from sqlite3 import Connection

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.db.connection import get_connection
from app.models.domain import ArchiveStatus, ScreeningSessionRead, SessionCreate, SortBy
from app.repositories import archive_repo, jd_repo, resume_repo, score_repo, session_repo
from app.services.ranking_service import normalize_weights, rank_scores, validate_weights

router = APIRouter(prefix="/api/sessions", tags=["sessions"])


class WeightPatch(BaseModel):
    weights: dict[str, int] | None = None
    changed_key: str | None = None
    changed_value: int | None = None


def validate_full_weights(weights: dict[str, int]) -> None:
    """验证完整权重对象：键必须正确，值必须在0-100之间，总和必须等于100"""
    expected = {"education", "project", "internship", "skill"}
    if set(weights) != expected:
        raise ValueError("Invalid weight keys")
    for key, value in weights.items():
        if not isinstance(value, int) or value < 0 or value > 100:
            raise ValueError(f"Weight for {key} must be between 0 and 100")
    if sum(weights.values()) != 100:
        raise ValueError("Weights must sum to 100")


@router.post("", response_model=ScreeningSessionRead)
def create_session(payload: SessionCreate, conn: Connection = Depends(get_connection)) -> dict:
    if not jd_repo.get_jd(conn, payload.jd_id):
        raise HTTPException(status_code=404, detail="JD not found")
    return session_repo.create_session(conn, payload.jd_id)


@router.get("/{session_id}")
def get_session(session_id: int, conn: Connection = Depends(get_connection)) -> dict:
    session = session_repo.get_session(conn, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    jd = jd_repo.get_jd(conn, session["jd_id"])
    return {
        "session": session,
        "jd": jd,
        "resumes": [],
        "rankings": [],
    }


@router.get("/{session_id}/rankings")
def get_rankings(session_id: int, sort_by: SortBy = "overall", conn: Connection = Depends(get_connection)) -> list[dict]:
    session = session_repo.get_session(conn, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    scores = score_repo.list_scores_by_session(conn, session_id)
    return rank_scores(scores, session["weights"], sort_by)


@router.get("/{session_id}/archive")
def list_archive_candidates(
    session_id: int,
    status: ArchiveStatus,
    sort_by: SortBy = "overall",
    conn: Connection = Depends(get_connection),
) -> list[dict]:
    session = session_repo.get_session(conn, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    scores = score_repo.list_scores_by_session_and_archive_status(conn, session_id, status)
    return rank_scores(scores, session["weights"], sort_by)


@router.patch("/{session_id}/weights")
def update_weights(session_id: int, payload: WeightPatch, conn: Connection = Depends(get_connection)) -> dict:
    session = session_repo.get_session(conn, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    try:
        if payload.weights is not None:
            weights = payload.weights
            validate_full_weights(weights)
        elif payload.changed_key is not None and payload.changed_value is not None:
            weights = normalize_weights(session["weights"], payload.changed_key, payload.changed_value)
        else:
            raise ValueError("Provide weights or changed_key and changed_value")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return session_repo.update_weights(conn, session_id, weights)


@router.delete("/{session_id}/history")
def reset_session_history(session_id: int, conn: Connection = Depends(get_connection)) -> dict:
    session = session_repo.get_session(conn, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    deleted_scores = score_repo.delete_scores_by_session(conn, session_id)
    deleted_archives = archive_repo.delete_archives_by_session(conn, session_id)
    deleted_resumes = resume_repo.delete_resumes_by_session(conn, session_id)
    return {
        "deleted_scores": deleted_scores,
        "deleted_archives": deleted_archives,
        "deleted_resumes": deleted_resumes
    }

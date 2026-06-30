from sqlite3 import Connection

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.db.connection import get_connection
from app.repositories import archive_repo, log_repo, resume_repo

router = APIRouter(prefix="/api/resumes", tags=["archive"])


class ArchiveUpdate(BaseModel):
    status: str


@router.patch("/{resume_id}/archive")
def update_archive(resume_id: int, payload: ArchiveUpdate, conn: Connection = Depends(get_connection)) -> dict:
    if not resume_repo.get_resume(conn, resume_id):
        raise HTTPException(status_code=404, detail="Resume not found")
    try:
        archive = archive_repo.set_archive_status(conn, resume_id, payload.status)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    log_repo.create_log(conn, "archive_updated", archive, resume_id=resume_id)
    return archive

from sqlite3 import Connection

from fastapi import APIRouter, Depends, HTTPException

from app.db.connection import get_connection
from app.models.domain import JDCreate, JDRead
from app.repositories import jd_repo, session_repo

router = APIRouter(prefix="/api/jds", tags=["jds"])


@router.get("", response_model=list[JDRead])
def list_jds(conn: Connection = Depends(get_connection)) -> list[dict]:
    return jd_repo.list_jds(conn)


@router.post("", response_model=JDRead)
def create_jd(payload: JDCreate, conn: Connection = Depends(get_connection)) -> dict:
    return jd_repo.create_jd(conn, payload)


@router.get("/{jd_id}", response_model=JDRead)
def get_jd(jd_id: int, conn: Connection = Depends(get_connection)) -> dict:
    jd = jd_repo.get_jd(conn, jd_id)
    if not jd:
        raise HTTPException(status_code=404, detail="JD not found")
    return jd


@router.delete("/{jd_id}")
def delete_jd(jd_id: int, conn: Connection = Depends(get_connection)) -> dict:
    try:
        return jd_repo.soft_delete_jd(conn, jd_id)
    except ValueError as exc:
        detail = str(exc)
        status_code = 404 if detail == "JD not found" else 400
        raise HTTPException(status_code=status_code, detail=detail) from exc


@router.get("/{jd_id}/sessions")
def list_sessions_by_jd(jd_id: int, conn: Connection = Depends(get_connection)) -> list[dict]:
    jd = jd_repo.get_jd(conn, jd_id)
    if not jd:
        raise HTTPException(status_code=404, detail="JD not found")
    return session_repo.list_sessions_by_jd(conn, jd_id)

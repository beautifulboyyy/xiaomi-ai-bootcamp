from fastapi import APIRouter, Depends, HTTPException
from sqlite3 import Connection

from app.db.connection import get_connection
from app.services.insights_service import build_insights

router = APIRouter(tags=["insights"])


@router.get("/api/sessions/{session_id}/insights")
def get_insights(session_id: int, conn: Connection = Depends(get_connection)) -> dict:
    """返回反馈洞察看板所需的全部聚合数据"""
    try:
        return build_insights(conn, session_id)
    except ValueError as exc:
        if str(exc) == "Session not found":
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        raise

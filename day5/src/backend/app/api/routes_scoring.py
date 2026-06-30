import json
from sqlite3 import Connection

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse

from app.config import get_settings
from app.db.connection import connect, get_connection
from app.repositories import archive_repo, score_repo, session_repo
from app.services.ai_service import AIService
from app.services.scoring_service import score_session_stream

router = APIRouter(prefix="/api/sessions/{session_id}/scores", tags=["scoring"])


def encode_sse(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


@router.get("/stream")
async def stream_scores(session_id: int):
    ai_service = AIService(get_settings())

    async def generate():
        with connect() as conn:
            async for message in score_session_stream(conn, session_id, ai_service):
                yield encode_sse(message["event"], message["data"])

    return StreamingResponse(generate(), media_type="text/event-stream")


@router.delete("")
def reset_scores(session_id: int, conn: Connection = Depends(get_connection)) -> dict:
    session = session_repo.get_session(conn, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    deleted_scores = score_repo.delete_scores_by_session(conn, session_id)
    deleted_archives = archive_repo.delete_archives_by_session(conn, session_id)
    return {
        "deleted_scores": deleted_scores,
        "deleted_archives": deleted_archives
    }

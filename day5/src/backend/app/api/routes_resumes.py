from pathlib import Path
from sqlite3 import Connection
from urllib.parse import quote

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import FileResponse

from app.db.connection import get_connection
from app.repositories import resume_repo, session_repo
from app.services.pdf_service import extract_pdf_text, infer_candidate_name

router = APIRouter(prefix="/api/sessions/{session_id}/resumes", tags=["resumes"])

UPLOAD_DIR = Path(__file__).resolve().parents[2] / "upload"


def save_pdf_file(session_id: int, filename: str, content: bytes) -> str:
    session_dir = UPLOAD_DIR / str(session_id)
    session_dir.mkdir(parents=True, exist_ok=True)
    file_path = session_dir / filename
    file_path.write_bytes(content)
    return str(file_path)


@router.post("")
async def upload_resumes(
    session_id: int,
    files: list[UploadFile] = File(...),
    conn: Connection = Depends(get_connection),
) -> dict:
    if not session_repo.get_session(conn, session_id):
        raise HTTPException(status_code=404, detail="Session not found")
    uploaded = []
    failed = []
    for file in files:
        content = await file.read()
        try:
            text = extract_pdf_text(content)
            filename = file.filename or "resume.pdf"
            name = infer_candidate_name(filename, text)
            try:
                file_path = save_pdf_file(session_id, filename, content)
            except Exception:
                file_path = None
            uploaded.append(resume_repo.create_resume(conn, session_id, filename, name, text, file_path))
        except Exception as exc:
            failed.append({"filename": file.filename, "error": str(exc)})
    return {"uploaded": uploaded, "failed": failed}


@router.get("/{resume_id}/file")
async def download_resume_file(
    session_id: int,
    resume_id: int,
    conn: Connection = Depends(get_connection),
) -> FileResponse:
    if not session_repo.get_session(conn, session_id):
        raise HTTPException(status_code=404, detail="Session not found")
    resume = resume_repo.get_resume(conn, resume_id)
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    if resume["session_id"] != session_id:
        raise HTTPException(status_code=404, detail="Resume not found in this session")
    if not resume["file_path"]:
        raise HTTPException(status_code=404, detail="Original file not available")
    file_path = Path(resume["file_path"])
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found on disk")
    encoded_name = quote(resume["original_filename"])
    return FileResponse(
        path=str(file_path),
        media_type="application/pdf",
        headers={"Content-Disposition": f"inline; filename*=UTF-8''{encoded_name}"},
    )

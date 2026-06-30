from fastapi import FastAPI

from app.api import routes_archive, routes_archive_advice, routes_feedback, routes_insights, routes_jds, routes_resumes, routes_scoring, routes_sessions
from app.db.connection import connect
from app.db.seed import seed_preset_jds
from app.db.schema import init_schema


app = FastAPI(title="Resume Screening MVP")
app.include_router(routes_jds.router)
app.include_router(routes_sessions.router)
app.include_router(routes_resumes.router)
app.include_router(routes_scoring.router)
app.include_router(routes_archive.router)
app.include_router(routes_archive_advice.router)
app.include_router(routes_feedback.router)
app.include_router(routes_insights.router)


@app.on_event("startup")
def startup() -> None:
    with connect() as conn:
        init_schema(conn)
        seed_preset_jds(conn)
        conn.commit()


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}

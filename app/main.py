"""FastAPI application factory for Smart Tasks API."""
from fastapi import FastAPI

from app.database import init_db
from app.routers import auth, comments, projects, tasks, users

app = FastAPI(
    title="Smart Tasks API",
    description="REST-сервис для управления проектами, задачами и умного назначения исполнителей.",
    version="1.0.0",
)


@app.on_event("startup")
def on_startup() -> None:
    """Initialize SQLite database automatically on local startup."""
    init_db()


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    """Return application health status."""
    return {"status": "ok"}


app.include_router(auth.router)
app.include_router(users.router)
app.include_router(projects.router)
app.include_router(tasks.router)
app.include_router(comments.router)

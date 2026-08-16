"""FastAPI application entry point for AI Internship Application Agent."""

from __future__ import annotations

from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api import (
    application_router,
    assistant_router,
    auth_router,
    internship_router,
    interview_router,
    matching_router,
    resume_router,
    roadmap_router,
)
from app.core.config import get_settings
from app.core.exceptions import AppException
from app.database.connection import init_db

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("app.main")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle manager for startup and shutdown events."""
    logger.info("Initializing database schema...")
    await init_db()
    logger.info("Database initialized successfully.")
    yield
    logger.info("Application shutdown complete.")


settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    description="Full-stack AI Internship Application Multi-Agent System with RAG matching, Resume Parser, ATS Analyzer, Interview Preparation, and Career Copilot.",
    version="1.0.0",
    lifespan=lifespan,
)

# ── CORS Setup ──────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Global Domain Exception Handler ─────────────────────────────
@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException):
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"detail": exc.message},
    )


# ── Mount Routers (Under /api prefix and directly for compatibility)
api_routers = [
    auth_router,
    resume_router,
    internship_router,
    matching_router,
    application_router,
    interview_router,
    roadmap_router,
    assistant_router,
]

for router in api_routers:
    app.include_router(router, prefix="/api")


@app.get("/", tags=["Health"])
@app.get("/health", tags=["Health"])
async def health_check():
    """System health check and status."""
    return {
        "status": "healthy",
        "app": settings.app_name,
        "version": "1.0.0",
        "chroma_mode": settings.chroma_mode,
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)

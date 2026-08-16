"""API routers package."""

from app.api.auth import router as auth_router
from app.api.resume import router as resume_router
from app.api.internships import router as internship_router
from app.api.matching import router as matching_router
from app.api.applications import router as application_router
from app.api.interview import router as interview_router
from app.api.roadmap import router as roadmap_router
from app.api.assistant import router as assistant_router

__all__ = [
    "auth_router",
    "resume_router",
    "internship_router",
    "matching_router",
    "application_router",
    "interview_router",
    "roadmap_router",
    "assistant_router",
]

"""Career Copilot conversational assistant API endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.database.connection import get_db
from app.models.resume import Resume
from app.models.user import UserProfile
from app.schemas.assistant import ChatRequest, ChatResponse
from app.schemas.auth import UserPublic
from app.services.assistant_service import AssistantService

router = APIRouter(prefix="/assistant", tags=["Career Assistant"])


@router.post("/chat", response_model=ChatResponse)
async def chat_with_assistant(
    payload: ChatRequest,
    current_user: UserPublic = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Chat with the AI Career Copilot for personalized guidance."""
    # Gather student context
    result = await db.execute(
        select(UserProfile).where(UserProfile.user_id == current_user.id)
    )
    profile = result.scalars().first()

    resume_res = await db.execute(
        select(Resume)
        .where(Resume.user_id == current_user.id)
        .order_by(Resume.uploaded_at.desc())
    )
    resume = resume_res.scalars().first()

    skills = (profile.skills if profile else None) or []
    if resume and resume.parsed_skills:
        skills = list(set(skills + resume.parsed_skills))

    interests = (profile.career_interests if profile else None) or []
    university = profile.university if profile else "N/A"
    degree = profile.degree if profile else "N/A"

    student_context = (
        f"Student Name: {current_user.full_name}, "
        f"University: {university}, Degree: {degree}, "
        f"Skills: {', '.join(skills) if skills else 'None recorded'}, "
        f"Interests: {', '.join(interests) if interests else 'General tech'}."
    )

    service = AssistantService()
    return await service.chat(
        message=payload.message,
        history=payload.history,
        student_context=student_context,
    )

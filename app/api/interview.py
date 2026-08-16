"""Interview preparation API endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.database.connection import get_db
from app.schemas.auth import UserPublic
from app.schemas.interview import InterviewAnswerSubmit, InterviewGenerateRequest
from app.services.interview_service import InterviewService

router = APIRouter(prefix="/interview", tags=["Interview Preparation"])


@router.post("/generate")
async def generate_questions(
    payload: InterviewGenerateRequest,
    current_user: UserPublic = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Generate role-specific interview questions and create a session."""
    service = InterviewService(db)
    result = await service.create_session(
        user_id=current_user.id,
        role_title=payload.role_title,
        internship_id=payload.internship_id,
        count=payload.question_count,
    )
    return result


@router.post("/evaluate")
async def evaluate_answers(
    payload: InterviewAnswerSubmit,
    current_user: UserPublic = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Submit answers and receive AI evaluation and feedback."""
    service = InterviewService(db)
    try:
        return await service.evaluate(
            session_id=payload.session_id,
            answers=payload.answers,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

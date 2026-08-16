"""Matching API endpoints — RAG-powered job-resume compatibility scoring."""

from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.database.connection import get_db
from app.schemas.auth import UserPublic
from app.services.matching_service import MatchingService

router = APIRouter(prefix="/matching", tags=["Matching"])


class MatchRequest(BaseModel):
    extra_skills: Optional[List[str]] = None
    top_k: int = 10


@router.post("")
async def match_internships(
    payload: MatchRequest = MatchRequest(),
    current_user: UserPublic = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Run the multi-agent matching pipeline and return scored results."""
    service = MatchingService(db)
    return await service.match_for_user(
        user_id=current_user.id,
        extra_skills=payload.extra_skills,
        top_k=payload.top_k,
    )

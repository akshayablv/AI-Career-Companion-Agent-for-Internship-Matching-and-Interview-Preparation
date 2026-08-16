"""Career roadmap API endpoints — skill gap analysis and learning paths."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.database.connection import get_db
from app.schemas.auth import UserPublic
from app.schemas.roadmap import RoadmapRequest
from app.services.roadmap_service import RoadmapService

router = APIRouter(prefix="/roadmap", tags=["Career Roadmap"])


@router.post("")
async def generate_roadmap(
    payload: RoadmapRequest,
    current_user: UserPublic = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Generate a personalized skill gap analysis and learning roadmap."""
    service = RoadmapService(db)
    return await service.generate_roadmap(
        user_id=current_user.id,
        target_role=payload.target_role,
        current_skills=payload.current_skills,
    )

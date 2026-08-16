"""Internship listing API endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.database.connection import get_db
from app.schemas.auth import UserPublic
from app.services.internship_service import InternshipService

router = APIRouter(prefix="/internships", tags=["Internships"])


@router.post("/seed")
async def seed_internships(
    current_user: UserPublic = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Seed the internship knowledge base (250 mock listings)."""
    service = InternshipService(db)
    count = await service.seed_and_index()
    return {"message": f"Seeded {count} internships into database and vector store"}


@router.get("")
async def list_internships(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    current_user: UserPublic = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List internship listings from the database."""
    service = InternshipService(db)
    return await service.list_all(skip=skip, limit=limit)


@router.get("/search")
async def search_internships(
    q: str = Query(..., min_length=1),
    top_k: int = Query(10, ge=1, le=50),
    current_user: UserPublic = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Semantic search through internship knowledge base."""
    service = InternshipService(db)
    return await service.search(q, top_k=top_k)

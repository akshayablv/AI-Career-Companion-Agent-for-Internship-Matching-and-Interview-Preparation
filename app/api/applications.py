"""Application tracking API endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user
from app.database.connection import get_db
from app.schemas.application import ApplicationPrepareRequest, ApplicationStatusUpdate
from app.schemas.auth import UserPublic
from app.services.application_service import ApplicationService

router = APIRouter(prefix="/applications", tags=["Applications"])


@router.post("/prepare", status_code=status.HTTP_201_CREATED)
async def prepare_application(
    payload: ApplicationPrepareRequest,
    current_user: UserPublic = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Generate tailored resume, cover letter, and create tracked application."""
    service = ApplicationService(db)
    try:
        result = await service.prepare_application(
            user_id=current_user.id,
            internship_id=payload.internship_id,
        )
        return {"message": "Application prepared successfully", "application": result}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("")
async def list_applications(
    current_user: UserPublic = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List all tracked applications for the current user."""
    service = ApplicationService(db)
    return await service.list_applications(current_user.id)


@router.patch("/{application_id}/status")
async def update_status(
    application_id: str,
    payload: ApplicationStatusUpdate,
    current_user: UserPublic = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update an application's status."""
    service = ApplicationService(db)
    try:
        result = await service.update_status(
            user_id=current_user.id,
            application_id=application_id,
            status=payload.status,
            notes=payload.notes,
        )
        return {"message": "Status updated", "application": result}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

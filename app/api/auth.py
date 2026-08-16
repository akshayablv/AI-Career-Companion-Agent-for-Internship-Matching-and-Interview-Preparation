"""Authentication API endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AuthenticationError, DuplicateError
from app.database.connection import get_db
from app.schemas.auth import LoginRequest, SignupRequest, UserPublic
from app.services.auth_service import AuthService
from app.api.dependencies import get_current_user

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/signup", status_code=status.HTTP_201_CREATED)
async def signup(
    payload: SignupRequest,
    response: Response,
    db: AsyncSession = Depends(get_db),
):
    """Register a new student account."""
    service = AuthService(db)
    try:
        result = await service.signup(
            email=payload.email,
            password=payload.password,
            full_name=payload.full_name,
            skills=payload.skills,
            career_interests=payload.career_interests,
            university=payload.university,
            degree=payload.degree,
        )
    except DuplicateError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc

    # Set HTTP-only cookies
    response.set_cookie("access_token", result["access_token"], httponly=True, samesite="lax")
    response.set_cookie("refresh_token", result["refresh_token"], httponly=True, samesite="lax")

    return result


@router.post("/login")
async def login(
    payload: LoginRequest,
    response: Response,
    db: AsyncSession = Depends(get_db),
):
    """Authenticate and receive tokens."""
    service = AuthService(db)
    try:
        result = await service.login(payload.email, payload.password)
    except AuthenticationError as exc:
        raise HTTPException(status_code=401, detail=str(exc)) from exc

    response.set_cookie("access_token", result["access_token"], httponly=True, samesite="lax")
    response.set_cookie("refresh_token", result["refresh_token"], httponly=True, samesite="lax")

    return result


@router.post("/logout")
async def logout(response: Response):
    """Clear authentication cookies."""
    response.delete_cookie("access_token")
    response.delete_cookie("refresh_token")
    return {"message": "Logged out"}


@router.get("/me")
async def me(current_user: UserPublic = Depends(get_current_user)):
    """Return the current authenticated user."""
    return current_user

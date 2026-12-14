"""Auth endpoints — mirrors the original Node /auth surface."""

from fastapi import APIRouter, Depends, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db, get_settings
from app.core.config import Settings
from app.core.security import clear_auth_cookie, create_access_token, set_auth_cookie
from app.models.user import User
from app.schemas.auth import (
    EmailRequest,
    GoogleLoginRequest,
    LoginRequest,
    ResetPasswordRequest,
    SignupRequest,
    VerifyEmailRequest,
)
from app.schemas.user import AuthUser
from app.services import auth_service

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/signup", status_code=201)
async def signup(payload: SignupRequest, session: AsyncSession = Depends(get_db)):
    user = await auth_service.signup(session, payload)
    return {
        "success": True,
        "message": "User created successfully",
        "user": {"id": str(user.id), "name": user.name, "email": user.email},
    }


@router.post("/login")
async def login(
    payload: LoginRequest,
    response: Response,
    session: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
):
    user = await auth_service.login(session, payload)
    token = create_access_token(user.id, settings)
    set_auth_cookie(response, token, settings)
    return {
        "success": True,
        "message": "Login successful",
        "user": AuthUser.model_validate(user).model_dump(mode="json"),
    }


@router.post("/send-verification-otp")
async def send_verification_otp(
    payload: EmailRequest,
    session: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
):
    await auth_service.send_verification_otp(session, payload.email, settings)
    return {"success": True, "message": "OTP sent"}


@router.post("/verify-email")
async def verify_email(
    payload: VerifyEmailRequest,
    response: Response,
    session: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
):
    user = await auth_service.verify_email_otp(session, payload, settings)
    token = create_access_token(user.id, settings)
    set_auth_cookie(response, token, settings)
    return {
        "success": True,
        "message": "Email verified",
        "token": token,
        "user": AuthUser.model_validate(user).model_dump(mode="json"),
    }


@router.post("/forgot-password")
async def forgot_password(
    payload: EmailRequest,
    session: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
):
    await auth_service.forgot_password(session, payload.email, settings)
    return {"success": True, "message": "OTP sent"}


@router.post("/verify-reset-otp")
async def verify_reset_otp(payload: VerifyEmailRequest, session: AsyncSession = Depends(get_db)):
    await auth_service.verify_reset_otp(session, payload.email, payload.otp)
    return {"success": True}


@router.post("/reset-password")
async def reset_password(payload: ResetPasswordRequest, session: AsyncSession = Depends(get_db)):
    await auth_service.reset_password(session, payload)
    return {"success": True, "message": "Password updated"}


@router.post("/google")
async def google_login(
    payload: GoogleLoginRequest,
    response: Response,
    session: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
):
    user = await auth_service.google_login(session, payload, settings)
    token = create_access_token(user.id, settings)
    set_auth_cookie(response, token, settings)
    return {
        "success": True,
        "user": AuthUser.model_validate(user).model_dump(mode="json"),
    }


@router.post("/logout")
async def logout(
    response: Response,
    _: User = Depends(get_current_user),
    settings: Settings = Depends(get_settings),
):
    clear_auth_cookie(response, settings)
    return {"success": True, "message": "Logout successful"}

"""Business logic for signup, login, OTP verification and password reset."""

import logging
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.core.security import generate_otp, hash_password, verify_password
from app.core.time import utcnow
from app.models.otp import OtpCode
from app.models.user import User
from app.schemas.auth import (
    GoogleLoginRequest,
    LoginRequest,
    ResetPasswordRequest,
    SignupRequest,
    VerifyEmailRequest,
)
from app.services import email_service, email_templates, google_service

logger = logging.getLogger(__name__)

EMAIL_VERIFICATION = "email_verification"
PASSWORD_RESET = "password_reset"

EMAIL_DELIVERY_FAILED = "Unable to send email right now. Please try again later."


@dataclass(slots=True)
class AuthResult:
    user: User
    token: str | None = None


def _now() -> datetime:
    return utcnow()


def _is_expired(expires_at: datetime) -> bool:
    # Columns are `timestamp without time zone` storing UTC.
    if expires_at.tzinfo is not None:
        expires_at = expires_at.astimezone(timezone.utc).replace(tzinfo=None)
    return expires_at <= _now()


async def _get_user_by_email(session: AsyncSession, email: str) -> User | None:
    result = await session.execute(select(User).where(User.email == email))
    return result.scalar_one_or_none()


async def _require_user_by_email(session: AsyncSession, email: str) -> User:
    user = await _get_user_by_email(session, email)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user


async def _create_otp(
    session: AsyncSession, user_id: uuid.UUID, purpose: str, settings: Settings
) -> OtpCode:
    otp = OtpCode(
        user_id=user_id,
        otp=generate_otp(),
        purpose=purpose,
        expires_at=_now() + timedelta(minutes=settings.otp_expiry_minutes),
    )
    session.add(otp)
    await session.commit()
    return otp


async def _discard_otp(session: AsyncSession, otp: OtpCode) -> None:
    try:
        await session.delete(otp)
        await session.commit()
    except Exception:
        await session.rollback()
        logger.exception("Failed to clean up an undelivered OTP")


async def _deliver_otp(
    session: AsyncSession,
    otp: OtpCode,
    email: str,
    subject: str,
    html: str,
    settings: Settings,
    text: str | None = None,
) -> None:
    """Send the OTP email; remove the OTP row if delivery fails."""
    try:
        await email_service.send_email(email, subject, html, settings, text)
    except email_service.EmailDeliveryError:
        await _discard_otp(session, otp)
        raise HTTPException(status_code=502, detail=EMAIL_DELIVERY_FAILED) from None


async def _latest_valid_otp(
    session: AsyncSession, user_id: uuid.UUID, otp: str, purpose: str, *, verified: bool | None = None
) -> OtpCode | None:
    query = (
        select(OtpCode)
        .where(OtpCode.user_id == user_id, OtpCode.otp == otp, OtpCode.purpose == purpose)
        .order_by(OtpCode.created_at.desc())
    )
    if verified is not None:
        query = query.where(OtpCode.verified == verified)

    result = await session.execute(query)
    for candidate in result.scalars().all():
        if not _is_expired(candidate.expires_at):
            return candidate
    return None


async def signup(session: AsyncSession, payload: SignupRequest) -> User:
    existing = await _get_user_by_email(session, payload.email)
    if existing is not None:
        raise HTTPException(status_code=409, detail="User already exists")

    user = User(
        name=payload.name,
        email=payload.email,
        password_hash=hash_password(payload.password),
    )
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user


async def send_verification_otp(session: AsyncSession, email: str, settings: Settings) -> None:
    user = await _require_user_by_email(session, email)
    otp = await _create_otp(session, user.id, EMAIL_VERIFICATION, settings)
    content = email_templates.verification_email(
        name=user.name,
        code=otp.otp,
        expires_in_minutes=settings.otp_expiry_minutes,
        client_url=settings.client_url,
    )
    await _deliver_otp(
        session,
        otp,
        email,
        content.subject,
        content.html,
        settings,
        content.text,
    )


async def verify_email_otp(
    session: AsyncSession, payload: VerifyEmailRequest, settings: Settings
) -> User:
    user = await _require_user_by_email(session, payload.email)
    otp = await _latest_valid_otp(session, user.id, payload.otp, EMAIL_VERIFICATION)
    if otp is None:
        raise HTTPException(status_code=400, detail="Invalid OTP")

    user.is_verified = True
    user.verified_at = _now()
    await session.execute(
        delete(OtpCode).where(OtpCode.user_id == user.id, OtpCode.purpose == EMAIL_VERIFICATION)
    )
    await session.commit()
    await session.refresh(user)
    return user


async def login(session: AsyncSession, payload: LoginRequest) -> User:
    user = await _get_user_by_email(session, payload.email)
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    if not user.is_verified:
        raise HTTPException(status_code=403, detail="Please verify your email first")

    if not user.password_hash:
        raise HTTPException(status_code=403, detail="Please login via google OAUTH")

    if not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    return user


async def forgot_password(session: AsyncSession, email: str, settings: Settings) -> None:
    user = await _require_user_by_email(session, email)
    otp = await _create_otp(session, user.id, PASSWORD_RESET, settings)
    content = email_templates.password_reset_email(
        name=user.name,
        code=otp.otp,
        expires_in_minutes=settings.otp_expiry_minutes,
        client_url=settings.client_url,
    )
    await _deliver_otp(
        session,
        otp,
        email,
        content.subject,
        content.html,
        settings,
        content.text,
    )


async def verify_reset_otp(session: AsyncSession, email: str, otp_code: str) -> None:
    user = await _require_user_by_email(session, email)
    otp = await _latest_valid_otp(session, user.id, otp_code, PASSWORD_RESET)
    if otp is None:
        raise HTTPException(status_code=400, detail="Invalid OTP")

    otp.verified = True
    await session.commit()


async def reset_password(session: AsyncSession, payload: ResetPasswordRequest) -> None:
    user = await _require_user_by_email(session, payload.email)
    otp = await _latest_valid_otp(
        session, user.id, payload.otp, PASSWORD_RESET, verified=True
    )
    if otp is None:
        raise HTTPException(status_code=400, detail="OTP not verified")

    user.password_hash = hash_password(payload.new_password)
    await session.execute(
        delete(OtpCode).where(OtpCode.user_id == user.id, OtpCode.purpose == PASSWORD_RESET)
    )
    await session.commit()


async def google_login(session: AsyncSession, payload: GoogleLoginRequest, settings: Settings) -> User:
    if not settings.google_client_id:
        logger.error("GOOGLE_CLIENT_ID is not configured; rejecting Google sign-in")
        raise HTTPException(status_code=503, detail="Google sign-in is not configured")

    try:
        profile = google_service.verify_google_credential(
            payload.credential, settings.google_client_id
        )
    except Exception as exc:  # google-auth raises several error types
        logger.warning(
            "Google credential rejected (%s): %s", type(exc).__name__, exc
        )
        raise HTTPException(
            status_code=401, detail="Google sign-in could not be verified"
        ) from exc

    user = await _get_user_by_email(session, profile.email)
    if user is None:
        user = User(
            name=profile.name,
            email=profile.email,
            avatar_url=profile.picture,
            google_id=profile.sub,
            is_verified=True,
            verified_at=_now(),
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)
    elif not user.google_id:
        # Link an existing email/password account to Google on first use.
        user.google_id = profile.sub
        user.avatar_url = user.avatar_url or profile.picture
        await session.commit()
    return user

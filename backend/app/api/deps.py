"""Shared FastAPI dependencies."""

import uuid
from collections.abc import AsyncIterator

from fastapi import Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.core.security import decode_access_token
from app.models.user import User


def get_settings(request: Request) -> Settings:
    return request.app.state.settings


async def get_db(request: Request) -> AsyncIterator[AsyncSession]:
    async with request.app.state.db.session_factory() as session:
        yield session


async def get_current_user(
    request: Request,
    session: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> User:
    token = request.cookies.get(settings.jwt_cookie_name)
    if not token:
        raise HTTPException(status_code=401, detail="Unauthorized")

    user_id = decode_access_token(token, settings)
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token")

    try:
        parsed_id = uuid.UUID(user_id)
    except (TypeError, ValueError):
        raise HTTPException(status_code=401, detail="Invalid token") from None

    user = await session.get(User, parsed_id)
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid token")
    return user


async def ai_rate_limit(
    request: Request,
    user: User = Depends(get_current_user),
) -> None:
    limiter = getattr(request.app.state, "ai_rate_limiter", None)
    if limiter is not None and not limiter.allow(str(user.id)):
        raise HTTPException(
            status_code=429,
            detail="Too many AI requests. Please try again shortly.",
        )

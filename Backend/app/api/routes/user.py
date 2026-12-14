"""Current-user endpoint."""

from fastapi import APIRouter, Depends

from app.api.deps import get_current_user
from app.models.user import User
from app.schemas.user import UserPublic

router = APIRouter(prefix="/user", tags=["user"])


@router.get("/me")
async def get_current_user_profile(user: User = Depends(get_current_user)):
    return {"success": True, "user": UserPublic.model_validate(user).model_dump(mode="json")}

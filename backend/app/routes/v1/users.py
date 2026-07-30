"""Users router for version 1 REST API."""

import logging
from fastapi import APIRouter, HTTPException, Depends
from datetime import datetime

from app.database.postgres import GlobalSessionLocal
from app.database.models import User as DBUser
from app.routes.v1.auth import get_current_user_from_header
from app.models.v1_models import UserProfileResponse, UserRegisterRequest

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/users", tags=["v1 Users"])


@router.get("/profile", response_model=UserProfileResponse)
async def get_profile(user: DBUser = Depends(get_current_user_from_header)):
    """Retrieve the current user profile."""
    return UserProfileResponse(
        id=user.id,
        email=user.email,
        name=user.name,
        avatar=user.avatar,
        created_at=user.created_at,
        updated_at=user.updated_at
    )


@router.put("/profile", response_model=UserProfileResponse)
async def update_profile(request: UserRegisterRequest, user: DBUser = Depends(get_current_user_from_header)):
    """Update profile fields for the user."""
    db = GlobalSessionLocal()
    try:
        db_user = db.query(DBUser).filter(DBUser.id == user.id).first()
        if not db_user:
            raise HTTPException(status_code=404, detail="User not found.")
        if request.name is not None:
            db_user.name = request.name
        if request.email:
            db_user.email = request.email
        db_user.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(db_user)
        
        return UserProfileResponse(
            id=db_user.id,
            email=db_user.email,
            name=db_user.name,
            avatar=db_user.avatar,
            created_at=db_user.created_at,
            updated_at=db_user.updated_at
        )
    finally:
        db.close()

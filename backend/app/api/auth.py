
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.dependencies import get_current_user
from backend.app.models.user import User
from backend.app.core.database import get_db
from backend.app.schemas.auth import (
    UserSignup,
    UserLogin,
    UserResponse,
    TokenResponse
)
from backend.app.services.auth import (
    register_user,
    login_user
)

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/signup", response_model=UserResponse)
async def signup(
    data: UserSignup,
    db: AsyncSession = Depends(get_db)
):
    try:
        return await register_user(db, data)

    except ValueError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error)
        )


@router.post("/login", response_model=TokenResponse)
async def login(
    data: UserLogin,
    db: AsyncSession = Depends(get_db)
):
    try:
        token, user = await login_user(
            db,
            data.email,
            data.password
        )

        return {
            "access_token": token,
            "token_type": "bearer"
        }

    except ValueError:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )


@router.get("/me", response_model=UserResponse)
async def get_me(
    current_user: User = Depends(get_current_user)
):
    return current_user

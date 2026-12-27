
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.user import User
from backend.app.schemas.auth import UserSignup
from backend.app.core.security import (
    hash_password,
    verify_password,
    create_access_token
)


async def register_user(
    db: AsyncSession,
    data: UserSignup
):
    # Check whether email already exists
    result = await db.execute(
        select(User).where(User.email == data.email)
    )

    if result.scalar_one_or_none():
        raise ValueError("Email already registered")

    # Check whether username already exists
    result = await db.execute(
        select(User).where(User.username == data.username)
    )

    if result.scalar_one_or_none():
        raise ValueError("Username already taken")

    user = User(
        username=data.username,
        email=data.email,
        password_hash=hash_password(data.password),
        role="fan"
    )

    db.add(user)
    await db.commit()
    await db.refresh(user)

    return user


async def login_user(
    db: AsyncSession,
    email: str,
    password: str
):
    result = await db.execute(
        select(User).where(User.email == email)
    )

    user = result.scalar_one_or_none()

    if not user or not verify_password(
        password,
        user.password_hash
    ):
        raise ValueError("Invalid email or password")

    token = create_access_token(
        user_id=user.id,
        role=user.role
    )

    return token, user

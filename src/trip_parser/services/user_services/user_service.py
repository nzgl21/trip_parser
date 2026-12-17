# services/user_service
# services/user_service.py
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from trip_parser.database.models import User


async def get_user(
    session: AsyncSession,
    user_id: int,
) -> User | None:
    """Получить пользователя по внутреннему ID."""
    return await session.get(User, user_id)


async def get_user_with_identities(
    session: AsyncSession,
    user_id: int,
) -> User | None:
    """Получить пользователя вместе со всеми его аккаунтами."""
    stmt = select(User).options(selectinload(User.identities)).where(User.id == user_id)

    result = await session.execute(stmt)
    return result.scalar_one_or_none()


# async def get_user_by_email(
#     session: AsyncSession,
#     email: str,
# ) -> User | None:
#     """Найти пользователя по email."""
#     stmt = select(User).where(User.email == email)

#     result = await session.execute(stmt)
#     return result.scalar_one_or_none()


async def create_user(
    session: AsyncSession,
    username: str | None = None,
    email: str | None = None,
) -> User:
    """Создать мастер-аккаунт."""
    user = User(
        username=username,
        email=email,
    )

    session.add(user)
    await session.flush()

    return user


async def update_user(
    session: AsyncSession,
    user_id: int,
    *,
    username: str | None = None,
    email: str | None = None,
) -> User | None:
    """Обновить данные пользователя."""
    user = await session.get(User, user_id)

    if user is None:
        return None

    if username is not None:
        user.username = username

    if email is not None:
        user.email = email

    await session.flush()

    return user

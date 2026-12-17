from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from trip_parser.database.models import User, UserIdentity


async def get_identity(
    session: AsyncSession,
    provider: str,
    provider_user_id: str,
) -> UserIdentity | None:
    """Найти внешний аккаунт по платформе и ID."""

    stmt = select(UserIdentity).where(
        UserIdentity.provider == provider,
        UserIdentity.provider_user_id == provider_user_id,
    )

    result = await session.execute(stmt)
    return result.scalar_one_or_none()


async def get_user_by_identity(
    session: AsyncSession,
    provider: str,
    provider_user_id: str,
) -> User | None:
    """Найти мастер-аккаунт по внешнему аккаунту."""

    stmt = (
        select(User)
        .join(UserIdentity)
        .where(
            UserIdentity.provider == provider,
            UserIdentity.provider_user_id == provider_user_id,
        )
    )

    result = await session.execute(stmt)
    return result.scalar_one_or_none()


async def get_user_identities(
    session: AsyncSession,
    user_id: int,
) -> list[UserIdentity]:
    """Получить все внешние аккаунты пользователя."""

    stmt = select(UserIdentity).where(UserIdentity.user_id == user_id)

    result = await session.execute(stmt)
    return list(result.scalars().all())


async def attach_identity(
    session: AsyncSession,
    user_id: int,
    provider: str,
    provider_user_id: str,
    username: str | None = None,
) -> UserIdentity:
    """Привязать внешний аккаунт к пользователю."""

    existing = await get_identity(
        session,
        provider,
        provider_user_id,
    )

    if existing is not None:
        if existing.user_id != user_id:
            raise ValueError("Аккаунт уже привязан к другому пользователю")

        return existing

    identity = UserIdentity(
        user_id=user_id,
        provider=provider,
        provider_user_id=provider_user_id,
        username=username,
    )

    session.add(identity)
    await session.flush()

    return identity


async def update_identity_username(
    session: AsyncSession,
    identity: UserIdentity,
    username: str | None,
) -> UserIdentity:
    """Обновить username внешнего аккаунта."""

    identity.username = username

    await session.flush()

    return identity


async def detach_identity(
    session: AsyncSession,
    user_id: int,
    identity_id: int,
) -> bool:
    """Отвязать внешний аккаунт от пользователя."""

    identity = await session.get(UserIdentity, identity_id)

    if identity is None or identity.user_id != user_id:
        return False

    await session.delete(identity)
    await session.flush()

    return True


from trip_parser.core.enums import Provider


async def get_or_create_user(
    session: AsyncSession,
    provider: Provider,
    provider_user_id: str,
    username: str | None = None,
) -> User:
    stmt = (
        select(User)
        .join(UserIdentity)
        .where(
            UserIdentity.provider == provider.value,
            UserIdentity.provider_user_id == provider_user_id,
        )
    )

    result = await session.execute(stmt)
    user = result.scalar_one_or_none()

    if user is not None:
        return user

    user = User(username=username)
    session.add(user)
    await session.flush()

    identity = UserIdentity(
        user_id=user.id,
        provider=provider,
        provider_user_id=provider_user_id,
        username=username,
    )

    session.add(identity)
    await session.flush()

    return user

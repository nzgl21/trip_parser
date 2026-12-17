from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from trip_parser.core.enums import Provider
from trip_parser.database.models.tracked_groups import TrackedGroup


async def create_tracked_group(
    session: AsyncSession,
    provider: Provider,
    provider_group_id: str,
    title: str,
    notes: str | None = None,
) -> TrackedGroup:
    """Добавляет группы в список отслеживаемых

    Args:
        session (AsyncSession): сессия
        provider (Provider): Объект Enum
        provider_group_id (str): id группы в Provider
        title (str): Название группы
        notes (str | None, optional): Текст. Defaults to None.

    Returns:
        TrackedGroup: Созданная группа
    """
    group = TrackedGroup(
        provider=provider,
        provider_group_id=provider_group_id,
        title=title,
        notes=notes,
    )

    session.add(group)
    await session.flush()

    return group


async def get_or_create_tracked_group(
    session: AsyncSession,
    provider: Provider,
    provider_group_id: str,
    title: str,
    notes: str | None = None,
) -> tuple[TrackedGroup, bool]:

    group = await get_tracked_group(
        session,
        provider,
        provider_group_id,
    )

    if group is not None:
        return group, False

    group = TrackedGroup(
        provider=provider,
        provider_group_id=provider_group_id,
        title=title,
        notes=notes,
    )

    session.add(group)
    await session.flush()

    return group, True


async def get_tracked_group(
    session: AsyncSession,
    group_id: int,
) -> TrackedGroup | None:
    return await session.get(TrackedGroup, group_id)


async def get_tracked_group(
    session: AsyncSession,
    provider: Provider,
    provider_group_id: str,
) -> TrackedGroup | None:
    stmt = select(TrackedGroup).where(
        TrackedGroup.provider == provider,
        TrackedGroup.provider_group_id == provider_group_id,
    )

    return await session.scalar(stmt)


async def get_tracked_group_by_provider_id(
    session: AsyncSession,
    provider: Provider,
    provider_group_id: str,
) -> TrackedGroup | None:
    stmt = select(TrackedGroup).where(
        TrackedGroup.provider == provider,
        TrackedGroup.provider_group_id == provider_group_id,
    )

    return await session.scalar(stmt)


async def get_tracked_groups(
    session: AsyncSession,
    provider: Provider | None = None,
    active_only: bool = False,
) -> list[TrackedGroup]:
    stmt = select(TrackedGroup)

    if provider is not None:
        stmt = stmt.where(TrackedGroup.provider == provider)

    if active_only:
        stmt = stmt.where(TrackedGroup.is_active.is_(True))

    result = await session.scalars(stmt)
    return list(result.all())


async def update_tracked_group(
    session: AsyncSession,
    group: TrackedGroup,
    *,
    title: str | None = None,
    notes: str | None = None,
    is_active: bool | None = None,
) -> TrackedGroup:
    if title is not None:
        group.title = title

    if notes is not None:
        group.notes = notes

    if is_active is not None:
        group.is_active = is_active

    await session.flush()
    return group


async def delete_tracked_group(
    session: AsyncSession,
    group: TrackedGroup,
) -> None:
    await session.delete(group)
    await session.flush()

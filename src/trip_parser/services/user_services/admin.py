from sqlalchemy import select, exists
from sqlalchemy.ext.asyncio import AsyncSession

from trip_parser.database.models import User, UserIdentity, AdminUser


async def is_user_admin(session: AsyncSession, user_id: int) -> bool:
    """Проверяет, является ли пользователь Админом

    Args:
        session (AsyncSession): Сессия
        user_id (int): ID пользователя из таблицы users

    Returns:
        bool: True/Fase
    """

    stmt = select(exists().where(AdminUser.user_id == user_id))

    return await session.scalar(stmt)

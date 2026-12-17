from collections.abc import Awaitable, Callable
from typing import Any

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject
from sqlalchemy.ext.asyncio import AsyncSession

from trip_parser.core.enums import Provider
from trip_parser.services.user_services.user_identity import get_or_create_user


class UserMiddleware(BaseMiddleware):
    """Получение пользователя из БД"""

    async def __call__(
        self,
        handler: Callable[
            [TelegramObject, dict[str, Any]],
            Awaitable[Any],
        ],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:

        session: AsyncSession = data["session"]

        telegram_user = data.get("event_from_user")

        # TODO username | firstname

        if telegram_user is None:
            data["user"] = None
            return await handler(event, data)

        user = await get_or_create_user(
            session=session,
            provider=Provider.TELEGRAM,
            provider_user_id=str(telegram_user.id),
            username=telegram_user.username,
        )

        await session.commit()

        data["user"] = user

        return await handler(event, data)

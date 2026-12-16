from collections.abc import Awaitable, Callable
from typing import Any

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject

from trip_parser.database.session import async_session_factory


class DatabaseMiddleware(BaseMiddleware):
    """Генерация сессий для ТГ БОТА"""

    async def __call__(
        self,
        handler: Callable[
            [TelegramObject, dict[str, Any]],
            Awaitable[Any],
        ],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:

        async with async_session_factory() as session:
            data["session"] = session

            return await handler(event, data)

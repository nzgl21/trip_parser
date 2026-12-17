import logging
from collections.abc import Awaitable, Callable
from typing import Any

from aiogram import BaseMiddleware
from aiogram.types import (
    TelegramObject,
    Message,
    CallbackQuery,
)
from sqlalchemy.ext.asyncio import AsyncSession

from trip_parser.database.models import User
from trip_parser.services.user_services.admin import is_user_admin

logger = logging.getLogger(__name__)


class AdminMiddleware(BaseMiddleware):
    """Проверка прав администратора."""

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
        user: User = data["user"]

        is_admin = await is_user_admin(
            session=session,
            user_id=user.id,
        )

        logger.info("Admin access cheking: is user_id=%s admin=%s", user.id, is_admin)

        if not is_admin:
            logger.warning(
                "Access denied: user_id=%s, event_type=%s",
                user.id,
                type(event).__name__,
            )

            if isinstance(event, Message):
                await event.answer("У вас нет доступа к этой команде.")

            elif isinstance(event, CallbackQuery):
                await event.answer(
                    "У вас нет доступа к этому действию.",
                    show_alert=True,
                )

            return

        logger.info(
            "Admin access granted: user_id=%s",
            user.id,
        )

        return await handler(event, data)

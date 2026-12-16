from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

from trip_parser.database.models import User

router = Router(name="start")


@router.message(CommandStart())
async def start_handler(
    message: Message,
    user: User | None,
):
    if user is None:
        await message.answer(
            "Привет! 👋\n\n"
            "Ты пока не зарегистрирован.\n"
            f"Telegram ID: {message.from_user.id}"
        )
        return

    await message.answer(
        "Привет! 👋\n\n"
        f"Твой ID: {user.id}\n"
        f"Telegram ID: {message.from_user.id}\n"
        f"Username: @{message.from_user.username or 'не указан'}\n\n"
        "Авторизация успешна!"
    )

from aiogram import Router
from aiogram.types import Message

from trip_parser.database.models import User
from trip_parser.llm import parse_search

router = Router(name="message")


@router.message()
async def start_handler(
    message: Message,
    user: User | None,
):
    parsed_text = await parse_search(message.text)
    await message.answer(
        "Привет! 👋\n\n"
        f"Твой ID: {user.id}\n"
        f"Telegram ID: {message.from_user.id}\n"
        f"Username: @{message.from_user.username or 'не указан'}\n\n"
        "Откуда Куда хочешь поехать?"
        f"{parsed_text}"
    )

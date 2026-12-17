from aiogram import Router
from aiogram.types import Message
from aiogram.filters import Command

from trip_parser.database.models import User
from trip_parser.llm import parse_search

admin_router = Router(name="Admin Router")


@admin_router.message(Command("admin"))
async def start_handler(
    message: Message,
    user: User | None,
):
    await message.answer("Панель администратора")

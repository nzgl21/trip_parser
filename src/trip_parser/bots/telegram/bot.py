import asyncio

from aiogram import Bot

from trip_parser.bots.telegram.dispatcher import (
    create_dispatcher,
)
from trip_parser.config import settings


async def main():
    bot = Bot(token=settings.telegram.bot_api_key.get_secret_value())
    dp = create_dispatcher()

    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())

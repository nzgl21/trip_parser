import asyncio
import logging

from aiogram import Bot

from trip_parser.bots.telegram.dispatcher import (
    create_dispatcher,
)
from trip_parser.config import settings


def setup_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

bot = Bot(token=settings.telegram.bot_api_key.get_secret_value())

async def main():
    setup_logging()

    dp = create_dispatcher()

    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())

import asyncio
import logging

from aiogram import Bot

from trip_parser.bots.telegram.dispatcher import (
    create_dispatcher,
)
from trip_parser.config import settings

from trip_parser.llm.agent import PoPutiAgent
from trip_parser.llm.memory.manager import MemoryManager
from langchain_openai import ChatOpenAI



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
    
    llm = ChatOpenAI(
        model=settings.llm.model,
        api_key=settings.llm.api_key.get_secret_value(),
    )
    
    memory = MemoryManager(
        host=settings.redis.host,
        port=settings.redis.port,
        db=7,
        model=settings.llm.model,
        max_tokens=1000,
        ttl=3600,
    )
    
    agent = PoPutiAgent(
        llm=llm,
        memory=memory,
    )
    
    dp["agent"] = agent
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())

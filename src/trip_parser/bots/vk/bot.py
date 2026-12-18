from vkbottle import Bot

import asyncio
import logging
from trip_parser.config import settings

from trip_parser.llm.agent import PoPutiAgent
from trip_parser.llm.memory.manager import MemoryManager
from langchain_openai import ChatOpenAI
from trip_parser.bots.vk.middlewares import DatabaseMiddleware, UserMiddleware, AgentMiddleware
from trip_parser.bots.vk.handlers import search



def setup_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


vk_bot = Bot(
    token=settings.vk.bot_api_key.get_secret_value(),
    skip_old_events=True
)

async def main():
    setup_logging()
    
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
    
    AgentMiddleware.set_agent(agent)
    
    vk_bot.labeler.message_view.register_middleware(DatabaseMiddleware)
    vk_bot.labeler.message_view.register_middleware(UserMiddleware)
    vk_bot.labeler.message_view.register_middleware(AgentMiddleware)
    
    vk_bot.labeler.load(search.search_router)


if __name__ == "__main__":
    asyncio.run(main())
    vk_bot.run()
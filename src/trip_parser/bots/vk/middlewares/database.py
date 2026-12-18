from vkbottle import BaseMiddleware
from vkbottle.bot import Message

from trip_parser.database.session import async_session_factory


class DatabaseMiddleware(BaseMiddleware[Message]):
    """Генерация сессий для VK-бота."""

    async def pre(self):
        self.session = async_session_factory()
        self.session = await self.session.__aenter__()

        self.send({"session": self.session})

    async def post(self):
        await self.session.close()
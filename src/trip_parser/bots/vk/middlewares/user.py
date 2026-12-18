from vkbottle import BaseMiddleware
from vkbottle.bot import Message
from sqlalchemy.ext.asyncio import AsyncSession

from trip_parser.core.enums import Provider
from trip_parser.services.user_services.user_identity import get_or_create_user
from trip_parser.database.session import async_session_factory


class UserMiddleware(BaseMiddleware[Message]):

    async def pre(self):
        print("USER MIDDLEWARE CALLED")

        vk_user_id = self.event.from_id

        if vk_user_id is None or vk_user_id < 0:
            self.send({"user": None})
            return

        async with async_session_factory() as session:
            user = await get_or_create_user(
                session=session,
                provider=Provider.VK,
                provider_user_id=str(vk_user_id),
                username=None,
            )

            await session.commit()

        self.send({"user": user})
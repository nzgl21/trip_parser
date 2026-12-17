from aiogram import Bot


class TelegramPublisher:
    def __init__(self, bot: Bot, chat_id: int):
        self.bot = bot
        self.chat_id = chat_id

    async def send_trip(self, text: str) -> None:
        await self.bot.send_message(
            chat_id=self.chat_id,
            text=text,
        )
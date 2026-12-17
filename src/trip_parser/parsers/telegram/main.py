import logging
from pathlib import Path

from telethon.sync import TelegramClient, events

from trip_parser.config import settings
from trip_parser.core.enums import Provider
from trip_parser.infrastructure.redis_client import RedisCacheBackend
from trip_parser.schemas.raw_trip import RawTripInfo
from trip_parser.services.trip_procces import MessageService
from trip_parser.database.session import async_session_factory
from trip_parser.services.tracked_groups.tracked_groups import (
    create_tracked_group,
    get_or_create_tracked_group,
    get_tracked_groups,
)
from trip_parser.infrastructure.telegram_publisher import TelegramPublisher
from trip_parser.llm.agent import PoPutiAgent
from trip_parser.bots.telegram.bot import bot
from langchain_openai import ChatOpenAI


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

session_path = Path(settings.telethon.session_path)
session_path.parent.mkdir(parents=True, exist_ok=True)  # ← ключевая строка

redis_cache = RedisCacheBackend(
    host=settings.redis.host,
    port=settings.redis.port,
    db=settings.redis.db,
)
tg_publisher = TelegramPublisher(bot=bot, chat_id=settings.telegram.chat_id)

llm = ChatOpenAI(api_key=settings.llm.api_key.get_secret_value(), model=settings.llm.model)
agent = PoPutiAgent(llm=llm)

message_service = MessageService(
    cache_redis=redis_cache,
    tg_publisher=tg_publisher,
    agent=agent
    )




client = TelegramClient(
    settings.telethon.session_path, settings.telethon.api_id, settings.telethon.api_hash
)


async def is_tracked_chat(event: events.NewMessage.Event) -> bool:

    async with async_session_factory() as session:
        try:
            tracked_groups_list = await get_tracked_groups(
                session=session, provider=Provider.TELEGRAM, active_only=True
            )

            tracked_groups_list_ids = [
                gr.provider_group_id for gr in tracked_groups_list
            ]

            if str(event.chat_id) in tracked_groups_list_ids:
                return True
            else:
                return False

        except Exception as e:
            logging.warning("Ошибка при получении списка групп %s", e)
            return False




@client.on(events.NewMessage(outgoing=True, pattern=r"^/добавить$"))
async def handle_add_tracked_group(event: events.NewMessage.Event) -> None:
    """Добавить текущую группу в список отслеживаемых."""

    chat = await event.get_chat()

    if not event.is_group and not event.is_channel:
        await event.reply("Эту команду можно использовать только в группе.")
        return

    provider_group_id = str(event.chat_id)
    title = getattr(chat, "title", "Без названия")

    async with async_session_factory() as session:
        try:
            group, created = await get_or_create_tracked_group(
                session=session,
                provider=Provider.TELEGRAM,
                provider_group_id=provider_group_id,
                title=title,
                notes="Добавлено с помощью команды /ДОБАВИТЬ",
            )
            await session.commit()

        except Exception:
            await session.rollback()
            raise

    await client.delete_messages(event.chat_id, [event.id])


@client.on(
    events.NewMessage(
        func=is_tracked_chat,
    )
)
async def handle_tracked_message(
    event: events.NewMessage.Event,
) -> None:

    sender = await event.get_sender()

    raw_trip = RawTripInfo(
        provider=Provider.TELEGRAM,
        # Ссылка на сообщение
        text_url=f"https://t.me/c/{str(event.chat_id)[4:]}/{event.id}"
        if event.chat_id and str(event.chat_id).startswith("-100")
        else None,
        # Идентификатор автора в Telegram
        driver_provider_id=str(event.sender_id) if event.sender_id else None,
        # Имя автора
        driver_first_name=getattr(sender, "first_name", None),
        driver_last_name=getattr(sender, "last_name", None),
        # Дата публикации
        sent_at=event.date,
        # Идентификатор группы
        chat_id=event.chat_id,
        # Исходный текст
        raw_text=event.raw_text or "",
    )

    # TODO Парсер и сохранение в БД
    await message_service.handle(raw_trip)
    
    
    
from telethon import TelegramClient, events, utils
async def print_all_chats() -> None:
    print("\n========== МОИ ГРУППЫ И КАНАЛЫ ==========\n")

    async for dialog in client.iter_dialogs():
        if dialog.is_group or dialog.is_channel:
            entity = dialog.entity

            chat_id = utils.get_peer_id(entity)

            chat_type = (
                "Группа"
                if dialog.is_group
                else "Канал"
            )

            print(f"Название: {dialog.name}")
            print(f"Тип: {chat_type}")
            print(f"ID: {chat_id}")
            print(f"Username: @{entity.username}" if getattr(entity, "username", None) else "Username: отсутствует")
            print("-" * 50)


async def main() -> None:
    try:
        
        await client.start()
        # await print_all_chats()
        await client.run_until_disconnected()
    finally:
        await redis_cache.close()
        await client.disconnect()


if __name__ == "__main__":
    import asyncio

    asyncio.run(main())

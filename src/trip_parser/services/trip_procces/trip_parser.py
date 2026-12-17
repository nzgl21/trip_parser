# services/message_service.py

import logging
import hashlib
import re

from trip_parser.core.enums import Provider
from trip_parser.llm.agent import PoPutiAgent
from trip_parser.schemas.raw_trip import RawTripInfo
from trip_parser.services.trip_procces.create import create_trips
from trip_parser.database.session import async_session_factory
from trip_parser.infrastructure.redis_client import RedisCacheBackend
from trip_parser.infrastructure.telegram_publisher import TelegramPublisher

log = logging.getLogger(__name__)


"""
1. Является ли текст поездкой
2. Добавляли ли уже ее в бд
3. Обработать через LLM
...
4. Добавить в БД
"""


class MessageService:
    """Общая обработка входящих сообщений из любого источника."""

    def __init__(self, cache_redis: RedisCacheBackend, tg_publisher: TelegramPublisher, agent: PoPutiAgent):
        """Обработчик сообщений с поездками

        Args:
            cache_redis (RedisCacheBackend): Redis кэш для сокращения обращения к LLM, если поездка с таким же текстом была обработана
            tg_publisher (TelegramPublisher): Объект для публикаций поездок в телеграмм группе
            agent (PoPutiAgent): Агент для парсинга поездок
        """
        self.agent = agent
        self.redis = cache_redis
        self.tg_publisher = tg_publisher
        self.redis_ttl = (60 * 60) * 24

    async def handle(self, msg: RawTripInfo) -> None:

        log.info(f"Processing message: {msg}")
        
        text_hash = self._generate_text_hash(msg.raw_text)
        redis_key = f"processed_message:{text_hash}"

        try:
            
            is_new = await self.redis.exists(redis_key)
            
            if is_new: 
                log.info("Duplicate message, skipping")
                #TODO Что делать если поездка существует
                #Обновить, дату обновления поездки, добавить новые контакты
                return
                       
            
            result = await self._process(msg.raw_text)

            if result is None:
                log.info("No trip found in message")
                return

            # TODO:
            # 1. Сохранить исходное сообщение
            # 2. Сохранить найденную поездку
            # 3. Связать поездку с исходным сообщением
            log.info(f"Trip successfully parsed {result}")

            async with async_session_factory() as session:
                trips = await create_trips(
                    session=session,
                    parsed_data=result,
                    source_provider_name=msg.provider,
                    raw_text=msg.raw_text,
                    message_link=msg.text_url,
                )

                await session.commit()

                log.info("Поездка создана!")
                
            await self.redis.set(
                key=redis_key,
                value='proccessed',
                ttl= self.redis_ttl
            )
            
            await self.tg_publisher.send_trip(text=msg.raw_text)

        except Exception as e:
            log.exception("Ошибка в MessageService")

    async def _process(self, text: str):
        return await self.agent.parse_trip(text)

    @staticmethod
    def _generate_text_hash(text: str) -> str:
        "Получение хэша текста поездки для Redis"
        normalized = text.casefold()
        normalized = re.sub(r"https?://\S+", "", normalized)
        normalized = re.sub(r"[\W_]+", " ", normalized)
        normalized = " ".join(normalized.split())

        return hashlib.sha256(normalized.encode()).hexdigest()
    
    @staticmethod
    def _format_message(text: str) -> str:
        "Форматирует текст поездки для публикации"
        return text

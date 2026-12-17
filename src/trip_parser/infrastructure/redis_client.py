
import json
from typing import Any

from redis.asyncio import Redis

from trip_parser.config import settings



class RedisCacheBackend:
    def __init__(self, host: str, port: str, db: int):
        self.client = Redis(
            host=host,
            port = port,
            db=db,
        )

    async def set(
        self,
        key: str,
        value: Any,
        ttl: int = 1,
    ) -> None:
        serialized_value = json.dumps(
            value,
            ensure_ascii=False,
        )

        await self.client.set(
            key,
            serialized_value,
            ex=ttl,
        )

    async def get(self, key: str) -> Any | None:
        value = await self.client.get(key)

        if value is None:
            return None

        return json.loads(value)

    async def delete(self, key: str) -> int:
        return await self.client.delete(key)

    async def exists(self, key: str) -> bool:
        return bool(await self.client.exists(key))

    async def close(self) -> None:
        await self.client.aclose()

import tiktoken

from langchain_core.messages import (
    BaseMessage,
    HumanMessage,
    AIMessage,
    SystemMessage,
    trim_messages,
)
from langchain_community.chat_message_histories import (
    RedisChatMessageHistory,
)

class MemoryManager:

    def __init__(
        self,
        host: str,
        port: int,
        db: int,
        model: str,
        max_tokens: int = 1000,
        ttl: int = 60 * 60,
        password: str | None = None,
    ):
        self.max_tokens = max_tokens
        self.ttl = ttl

        try:
            self.encoding = tiktoken.encoding_for_model(model)
        except KeyError:
            self.encoding = tiktoken.get_encoding("cl100k_base")

        auth = f":{password}@" if password else ""
        self.redis_url = f"redis://{auth}{host}:{port}/{db}"

    def get_history(self, conversation_id: str):
        return RedisChatMessageHistory(
            session_id=conversation_id,
            url=self.redis_url,
            ttl=self.ttl,
        )

    def count_tokens(self, messages: list[BaseMessage]) -> int:
        total = 0

        for message in messages:
            total += 4
            total += len(
                self.encoding.encode(str(message.content))
            )

        return total + 2

    def trim(
        self,
        messages: list[BaseMessage],
    ) -> list[BaseMessage]:
        return trim_messages(
            messages,
            max_tokens=self.max_tokens,
            token_counter=self.count_tokens,
            strategy="last",
            start_on="human",
            include_system=True,
            allow_partial=False,
        )

from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

from trip_parser.schemas.structured_output import (
    ParseResult,
    TripsMessage,
)
from trip_parser.schemas import TripSearchQuery

from .system import SYSTEM_PROMPT
from .memory.manager import MemoryManager


class PoPutiAgent:
    def __init__(
        self,
        llm: ChatOpenAI,
        memory: MemoryManager = None,
    ):
        self.llm = llm
        self.memory = memory

        self.trip_parser = llm.with_structured_output(ParseResult)
        self.search_parser = llm.with_structured_output(TripSearchQuery)

    async def parse_trip(self, trip_message: str) -> ParseResult:
        messages = [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=trip_message),
        ]

        return (await self.trip_parser.ainvoke(messages)).result

    async def parse_search(
        self,
        search: str,
        conversation_id: str,
    ) -> TripSearchQuery:
        history = self.memory.get_history(conversation_id)
        messages = await history.aget_messages()

        context = [
            SystemMessage(content=SYSTEM_PROMPT),
            *messages,
            HumanMessage(content=search),
        ]

        context = self.memory.trim(context)

        result = await self.search_parser.ainvoke(context)

        await history.aadd_messages([
            HumanMessage(content=search),
            AIMessage(content=result.model_dump_json()),
        ])

        return result

from openai import AsyncOpenAI
from openai.types.chat import ChatCompletion

from trip_parser.config import settings
from trip_parser.schemas import ParseResult, SearchResult

from .system import SYSTEM_PROMPT

llm = AsyncOpenAI(
    api_key=settings.llm.api_key.get_secret_value(),
)

async def parse_trip(trip_message: str) -> ChatCompletion:
    parsed_trip = await llm.chat.completions.parse(
        model=settings.llm.model,
        messages=[
            {
                "role": "system", "content": SYSTEM_PROMPT
            },
            {
                "role": "user", "content": trip_message
            }
        ],
        response_format=ParseResult
    )
    return parsed_trip

async def parse_search(search: str) -> ChatCompletion:
    parsed_trip = await llm.chat.completions.parse(
        model=settings.llm.model,
        messages=[
            {
                "role": "system", "content": SYSTEM_PROMPT
            },
            {
                "role": "user", "content": search
            }
        ],
        response_format=SearchResult
    )
    return parsed_trip
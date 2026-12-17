from openai import AsyncOpenAI
from openai.types.chat import ChatCompletion

from trip_parser.config import settings
from trip_parser.schemas import ParseResult, SearchResult

from .system import SYSTEM_PROMPT

llm = AsyncOpenAI(
    api_key=settings.llm.api_key.get_secret_value(),
)

from trip_parser.schemas.structured_output import ParseResult, TripsMessage


async def parse_trip(trip_message: str) -> TripsMessage | None:
    completion = await llm.chat.completions.parse(
        model=settings.llm.model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": trip_message},
        ],
        response_format=ParseResult,  # ← сразу целевая модель
    )
    parsed = completion.choices[0].message.parsed.result
    return parsed


async def parse_search(search: str) -> ChatCompletion:
    # TODO настроиь параметры генерации.
    # МБ реализовать как инструмент,
    # чтобы был контект у модели.
    parsed_trip = await llm.chat.completions.parse(
        model=settings.llm.model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": search},
        ],
        response_format=SearchResult,
    )
    return parsed_trip.choices[0].message.parsed

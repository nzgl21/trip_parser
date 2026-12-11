from openai import AsyncOpenAI
from openai.types.chat import ChatCompletion
from trip_parser.config import settings
from .system import SYSTEM_PROMPT


llm = AsyncOpenAI(
    api_key=settings.llm.api_key.get_secret_value(),
)

async def parse_trip(trip_message: str) -> ChatCompletion:
    parsed_trip = await llm.chat.completions.create(
        model=settings.llm.model,
        messages=[
            {
                "role": "system", "content": SYSTEM_PROMPT
            },
            {
                "role": "user", "content": trip_message
            }
        ]
    )
    
    return parsed_trip
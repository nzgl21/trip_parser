from fastapi import FastAPI
from .config import settings
from typing import Annotated
from .llm import parse_trip


print(settings)

app = FastAPI(
    debug=settings.debug,
    description="Сервис парсинга поездок",
    title="По Пути"
)


from fastapi import Query

@app.post(path="/parse_trip")
async def post_first_endpoint(
    q: Annotated[str, Query(max_length=120, min_length=5)],
):
    
    return {"output": await parse_trip(q)}

import logging
from typing import Annotated

from fastapi import FastAPI

from .config import settings
from .llm import parse_search, parse_trip

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

app = FastAPI(
    debug=settings.debug, description="Сервис парсинга поездок", title="По Пути"
)


from fastapi import Query


@app.post(path="/parse_trip")
async def post_first_endpoint(
    q: Annotated[str, Query(max_length=120, min_length=5)],
):

    return {"output": await parse_trip(q)}


@app.post(path="/parse_search")
async def post_second_endpoint(
    q: Annotated[str, Query(max_length=120, min_length=5)],
):

    return {"output": await parse_search(q)}

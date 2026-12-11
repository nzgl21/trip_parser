from pydantic import BaseModel
from pydantic import Field
from typing import Annotated
from datetime import datetime


class Trip(BaseModel):
    """Схема для поездок. Содержит только города и время отправляения"""
    cities: list[str] = Field(description="Cities in trip", default_factory=list)
    departure_datetime: datetime = Field(description="Departure datetime from first city in trip")

class TripsMessage(BaseModel):
    car: str|None = Field(description='Car name', default=None)
    child_seat: bool = Field(description='Is there child seat', default=False)
    phone_numbers: list[str] = Field(description="Driver's phone numbers to call", default_factory=[])
    trips: list[Trip] = Field(description="Trips in message", default_factory=list)

class ParseResult(BaseModel):
    """Результат парсинга сообщения поездки"""
    result: TripsMessage | None = Field(description="Trips information, if this message is trip, else None")
    
    
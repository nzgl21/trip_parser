from datetime import date, datetime, time

from pydantic import BaseModel, Field


# Схемы для Structured Output для поездок
class Trip(BaseModel):
    """Схема для поездок. Содержит только города и время отправляения"""

    cities: list[str] = Field(description="Cities in trip", default_factory=list)
    departure_datetime: datetime = Field(
        description="Departure datetime from first city in trip"
    )


class TripsMessage(BaseModel):
    """Схема парсинга всех поездок в одном сообщении"""

    car: str | None = Field(description="Car name", default=None)
    child_seat: bool = Field(description="Is there child seat", default=False)
    phone_numbers: list[str] = Field(
        description="Driver's phone numbers to call", default_factory=list
    )
    trips: list[Trip] = Field(description="Trips in message", default_factory=list)


class ParseResult(BaseModel):
    """Результат парсинга сообщения поездки"""

    result: TripsMessage | None = Field(
        description="Trips information, if this message is trip, else None"
    )


# Схемы для. Structured Output для ЗАПРОСА ПОЛЬЗОВАТЕЛЯ


class SearchResult(BaseModel):
    """#TODO"""

    from_city: str = Field(description="From city search")
    to_city: str = Field(description="To city search")
    departure_date: date = Field(description="Trip Date")
    departure_time: time | None = Field(
        description="Departire time, if pointed", default=None
    )

class TripSearchQuery(BaseModel):
    result: SearchResult | None = Field(description="Результат парсинга, если данных достаточно")
    answer: str | None = Field(description="Ответ пользователю, каких данных недостаточно, что еще добавить пассажиру")

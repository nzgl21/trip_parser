import json

from sqlalchemy.ext.asyncio import AsyncSession

from trip_parser.database.models import Trip as TripModel
from trip_parser.database.models import TripStop
from trip_parser.schemas.structured_output import TripsMessage
from trip_parser.core.enums import TripStatus, Provider


from sqlalchemy.ext.asyncio import AsyncSession

from trip_parser.database.models import Trip as TripModel
from trip_parser.database.models import TripStop
from trip_parser.schemas.structured_output import TripsMessage
from trip_parser.core.enums import TripStatus, Provider


async def create_trips(
    session: AsyncSession,
    parsed_data: TripsMessage,
    source_provider_name: Provider,
    raw_text: str | None = None,
    driver_id: int | None = None,
    message_link: str | None = None,
) -> list[TripModel]:
    """Создает поездки из распарсенного сообщения."""

    ##TODO обогатить контакты из соцсети которрой пришла поездка

    if not parsed_data.trips:
        return []

    contacts = [
        {"type": "phone", "value": phone} for phone in parsed_data.phone_numbers
    ]

    created_trips = []

    for parsed_trip in parsed_data.trips:
        if not parsed_trip.cities:
            continue

        trip = TripModel(
            driver_id=driver_id,
            contacts=contacts,
            car=parsed_data.car,
            departure_time=parsed_trip.departure_datetime,
            source_provider_name=source_provider_name.value,
            has_child_seat=parsed_data.child_seat,
            raw_text=raw_text,
            message_link=message_link,
            status=TripStatus.ACTIVE.value,
        )

        trip.stops = [
            TripStop(
                city_name=city,
                stop_order=index,
                arrival_time=parsed_trip.departure_datetime,
            )
            for index, city in enumerate(parsed_trip.cities)
        ]

        session.add(trip)
        created_trips.append(trip)

    await session.flush()

    return created_trips

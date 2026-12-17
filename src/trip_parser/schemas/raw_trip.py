from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from trip_parser.core.enums import Provider


class RawTripInfo(BaseModel):
    """"""

    model_config = ConfigDict(extra="forbid")
    provider: Provider
    text_url: str | None
    driver_provider_id: int
    driver_first_name: str | None
    driver_last_name: str | None
    sent_at: datetime
    chat_id: int

    raw_text: str = Field(description="Сырой текст сообщения")

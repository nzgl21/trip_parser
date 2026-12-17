from enum import StrEnum


class Provider(StrEnum):
    TELEGRAM = "telegram"
    VK = "vk"
    MAX = "max"
    WEB = "web"
    WHATSAPP = "whatsapp"


class TripStatus(StrEnum):
    ACTIVE = "active"

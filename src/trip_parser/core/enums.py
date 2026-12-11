from enum import StrEnum

class Platform(StrEnum):
    TELEGRAM = "telegram"
    VK = "vk"
    MAX = "max"
    WEB = "web"
    WHATSAPP = "whatsapp"


class TripStatus(StrEnum):
    ACTIVE = 'active'

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class DataBaseSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="POSTGRES_",
        extra="ignore",
    )
    url: str = Field(description="Database url")
    db: str = Field(description="")
    user: str = Field(description="")
    password: str = Field(description="")


class RedisSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="REDIS_",
        extra="ignore",
    )

    host: str
    port: int
    db: int = 0

    @property
    def url(self) -> str:
        return f"redis://{self.host}:{self.port}/{self.db}"


class TelegramSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_prefix="TELEGRAM_", extra="ignore"
    )
    bot_api_key: SecretStr = Field(
        description="Telegram Bot API", default=SecretStr("")
    )
    
    chat_id: int = Field(
        description="Id канала в Телеграме для публикации поездок"
    )


class TelethonSettings(BaseSettings):
    """Для аккаунта в тг"""

    model_config = SettingsConfigDict(
        env_file=".env", env_prefix="TELETHON_", extra="ignore"
    )
    api_id: str = Field("")
    api_hash: str = Field("")
    phone: str = Field("")
    session_path: str = Field("sessions/telegram_userbot")


class LLMSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_prefix="LLM_", extra="ignore"
    )

    api_key: SecretStr = Field(default=SecretStr(""))
    model: str = "gpt-6-luna"
    temperature: float = 0.0
    max_tokens: int = 1024


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    debug: bool = Field(default=False)

    llm: LLMSettings = Field(default_factory=LLMSettings)

    telegram: TelegramSettings = Field(default_factory=TelegramSettings)

    db: DataBaseSettings = Field(default_factory=DataBaseSettings)

    telethon: TelethonSettings = Field(default_factory=TelethonSettings)

    redis: RedisSettings = Field(default_factory=RedisSettings)
    


settings = Settings()

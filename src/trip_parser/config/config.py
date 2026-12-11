from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class DataBaseSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file='.env',
        env_prefix="DB_",
        extra="ignore",
    )    
    url: str = Field(description="Database url")    

class LLMSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file='.env',
        env_prefix='LLM_',
        extra='ignore'
    )
    
    api_key: SecretStr = Field(default=SecretStr(""))
    model: str = "gpt-4o-mini"
    temperature: float = 0.0
    max_tokens: int = 1024

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file='.env',
        extra='ignore'
    )
    
    debug: bool = Field(default=False)
    
    
    llm: LLMSettings = Field(default_factory=LLMSettings)
    
    db: DataBaseSettings = Field(default_factory=DataBaseSettings)


settings = Settings()
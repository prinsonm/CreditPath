from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "CreditPath API"
    log_level: str = "INFO"
    database_url: str = "postgresql+psycopg://creditpath:creditpath@localhost:5432/creditpath"
    rabbitmq_url: str = "amqp://creditpath:creditpath@localhost:5672/%2F"
    reminders_queue: str = "reminders"


@lru_cache
def get_settings() -> Settings:
    return Settings()

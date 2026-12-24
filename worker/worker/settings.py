from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    log_level: str = "INFO"
    rabbitmq_url: str = "amqp://creditpath:creditpath@localhost:5672/%2F"
    exchange: str = "creditpath"
    dead_letter_exchange: str = "creditpath.dlx"
    reminders_queue: str = "reminders"
    reconnect_delay_seconds: float = 3.0


@lru_cache
def get_settings() -> Settings:
    return Settings()

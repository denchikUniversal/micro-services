from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg2://orders:orders@order-db:5432/orders"
    rabbitmq_url: str = "amqp://orderflow:orderflow@rabbitmq:5672/"

    catalog_service_url: str = "http://catalog-service:8000"
    payment_service_url: str = "http://payment-service:8000"
    
    payment_exchange_name: str = "payment.events"
    payment_queue_name: str = "payment.results"
    payment_succeeded_routing_key: str = "payment.succeeded"


settings = Settings()


@lru_cache
def get_settings() -> Settings:
    return settings

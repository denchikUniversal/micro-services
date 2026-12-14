from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    database_url = "postgresql+psycopg2://orders:orders@localhost:5434/orders"


settings = Settings()

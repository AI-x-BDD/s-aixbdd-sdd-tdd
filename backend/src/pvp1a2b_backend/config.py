from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "mysql+pymysql://pvp:pvp@127.0.0.1:3307/pvp1a2b?charset=utf8mb4"
    disconnect_timeout_seconds: float = 30

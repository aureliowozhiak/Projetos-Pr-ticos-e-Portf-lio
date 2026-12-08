from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    postgres_host: str = "localhost"
    postgres_port: int = 5434
    postgres_db: str = "public_api_dw"
    postgres_user: str = "api_user"
    postgres_password: str = "api_password"
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    log_level: str = "INFO"
    ingest_region: str = "americas"

    @property
    def sqlalchemy_url(self) -> str:
        return (
            f"postgresql+psycopg2://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )


settings = Settings()
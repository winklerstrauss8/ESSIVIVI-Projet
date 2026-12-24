from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "ESSIVIVI - Gestion des ventes"
    app_version: str = "1.0.0"
    debug: bool = True
    database_url: str = (
        "postgresql+psycopg://postgres:postgres@localhost:5432/gestion_ventes"
    )
    secret_key: str = "dev-secret-key-change-me"
    access_token_expire_minutes: int = 30

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
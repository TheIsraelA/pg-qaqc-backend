from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    jwt_secret_key: str  # required: the app won't start without it
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    database_url: str  # required


settings = Settings()
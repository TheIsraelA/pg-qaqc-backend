from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    jwt_secret_key: str  # required: the app won't start without it
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    database_url: str  # required
    cors_allowed_origins: str = "http://localhost:5173,https://pg-qaqc-frontend.vercel.app"

    @property
    def allowed_origins(self) -> list[str]:
        return [
            origin.strip()
            for origin in self.cors_allowed_origins.split(",")
            if origin.strip()
        ]


settings = Settings()

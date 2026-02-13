"""
Centralised configuration — loaded once from environment variables.

Uses Pydantic's BaseSettings so every value is validated at startup.
If a required key is missing, the app fails immediately with a clear message
rather than crashing mid-request.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings populated from .env / environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )

    # Environment 
    # "development" for local dev, "production" for App Engine / cloud.
    ENVIRONMENT: str = "development"

    # remove.bg 
    # Free usage ---> 50 API calls / month.  https://www.remove.bg/api
    REMOVE_BG_API_KEY: str

    #  ImgBB 
    # Free usage ---> no strict limit.  https://api.imgbb.com
    IMGBB_API_KEY: str

    # Upload constraints 
    MAX_FILE_SIZE_MB: int = 10
    ALLOWED_EXTENSIONS: set[str] = {".png", ".jpg", ".jpeg", ".webp"}

    # Server 
    PORT: int = 8000
    CORS_ORIGINS: list[str] = ["http://localhost:5173"]

    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT == "production"


# Singleton — import this everywhere.
# Following the clean structure as these are STATIC variables
settings = Settings()  # typeignore[call-arg]

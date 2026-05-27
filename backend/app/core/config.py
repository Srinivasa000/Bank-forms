from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "development"
    api_cors_origins: str = "http://localhost:3000"
    api_public_url: str = "http://127.0.0.1:8000"
    ollama_base_url: str = "http://127.0.0.1:11434"
    ollama_model: str = "phi3:mini"
    ollama_timeout_seconds: int = 120
    whisper_model: str = "base"
    whisper_device: str = "cpu"
    database_url: str = "sqlite:///./data/documents.db"
    local_storage_dir: str = "./data/storage"
    jwt_secret: str = Field(default="development-only-change-me")
    ocr_languages: str = "en,hi,ta,te,kn"
    ocr_gpu: bool = False

    model_config = SettingsConfigDict(env_file=(".env", "../.env"), env_file_encoding="utf-8", extra="ignore")

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.api_cors_origins.split(",") if origin.strip()]

    @property
    def is_development(self) -> bool:
        return self.app_env.lower() in {"development", "dev", "local", "test"}

    @property
    def easyocr_languages(self) -> tuple[str, ...]:
        return tuple(language.strip() for language in self.ocr_languages.split(",") if language.strip())

    @property
    def sqlite_path(self) -> Path:
        if self.database_url.startswith("sqlite:///"):
            return Path(self.database_url.removeprefix("sqlite:///"))
        return Path(self.database_url)

    @property
    def storage_path(self) -> Path:
        return Path(self.local_storage_dir)


@lru_cache
def get_settings() -> Settings:
    return Settings()

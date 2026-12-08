from functools import lru_cache
from pathlib import Path
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "KisanMitra AI"
    app_version: str = "1.0.0"
    database_url: str = f"sqlite:///{(BASE_DIR / 'kisanmitra.db').as_posix()}"
    secret_key: str = "kisanmitra-dev-secret-change-in-production"
    access_token_expire_minutes: int = 1440
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    gemini_api_key: str = ""
    gemini_model: str = "gemini-4-hydrogen"

    data_gov_api_key: str = ""
    openweather_api_key: str = ""

    model_weights_path: str = str((BASE_DIR.parent / "ml" / "models" / "kisanmitra_mobilenetv2.pt").resolve())
    upload_dir: str = str((BASE_DIR / "uploads").resolve())

    @property
    def cors_origin_list(self) -> List[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()

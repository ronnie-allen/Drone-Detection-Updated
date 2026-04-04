import os
from pathlib import Path
from pydantic_settings import BaseSettings

BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    MODEL_PATH: Path = BASE_DIR / "checkpoints" / "best.pt"
    TCN_MODEL_PATH: Path | None = None
    MAX_UPLOAD_SIZE: int = 500 * 1024 * 1024
    ALLOWED_EXTENSIONS: set[str] = {"mp4", "avi", "mov"}
    UPLOAD_DIR: Path = BASE_DIR / "static" / "uploads" / "input"
    OUTPUT_DIR: Path = BASE_DIR / "static" / "uploads" / "output"
    CONF_THRESHOLD: float = 0.25
    DEBUG: bool = False
    RATE_LIMIT: str = "10/minute"
    CLEANUP_HOURS: int = 24
    CORS_ORIGINS: list[str] = ["http://localhost:5173", "http://localhost:3000"]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()

os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
os.makedirs(settings.OUTPUT_DIR, exist_ok=True)

from pydantic_settings import BaseSettings
from typing import Literal
import os

class Settings(BaseSettings):
    APP_NAME: str = "Image processor"
    DEBUG: bool = True

    UPLOAD_DIR: str="uploads"
    PROCESSED_DIR: str="processed"

    MOCK_PROCESSING: bool = True
    PROCESSING_DELAY: int = 3

    ALLOWED_EXTENSIONS: set = {"jpg", "jpeg", "png", "gif", "webp"}
    MAX_FILE_SIZE: int = 10*1024*1024 # 10MB

    class Config:
        env_file = ".env"
        case_sensitive=True

settings = Settings()

os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
os.makedirs(settings.PROCESSED_DIR, exist_ok=True)
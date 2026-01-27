# backend/app/core/config.py
import os
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path

class Settings(BaseSettings):
    # Application
    APP_NAME: str = "Nyayadrishti Judicial Case Management"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # API
    API_V1_STR: str = "/api/v1"
    BACKEND_CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8000",
    ]
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    
    # Database - PostgreSQL
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL", 
        "postgresql://postgres:password@localhost:5432/nyayadrishti2"
    )
    
    # File paths
    BASE_DIR: Path = Path(__file__).parent.parent.parent
    DATA_DIR: Path = BASE_DIR / "data"
    CLEANED_DATA_DIR: Path = DATA_DIR / "cleaned"
    SIMULATED_DATA_DIR: Path = DATA_DIR / "simulated"
    
    # Model paths
    MODEL_DIR: Path = BASE_DIR / "models"
    
    # Cache
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379")
    CACHE_TTL: int = 300  # 5 minutes
    
    # Default passwords (for demo)
    DEFAULT_JUDGE_INITIAL_PASSWORD: str = "judge123"
    DEFAULT_LAWYER_INITIAL_PASSWORD: str = "lawyer123"
    DEFAULT_ADMIN_INITIAL_PASSWORD: str = "admin123"
    
    model_config = SettingsConfigDict(
        env_file = ".env",
        case_sensitive = True,
        env_file_encoding = "utf-8"
    )

settings = Settings()
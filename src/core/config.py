"""Application configuration."""

import os
from functools import lru_cache
from typing import List, Optional

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings."""

    # Environment
    ENV: str = Field(default="development")
    DEBUG: bool = Field(default=True)

    # API Configuration
    API_V1_STR: str = Field(default="/api/v1")
    PROJECT_NAME: str = Field(default="ML Pipeline")
    PROJECT_VERSION: str = Field(default="1.0.0")
    API_HOST: str = Field(default="0.0.0.0")
    API_PORT: int = Field(default=8000)

    # Security
    SECRET_KEY: str = Field(default="your-secret-key-change-in-production")
    ALGORITHM: str = Field(default="HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=30)

    # Database
    DATABASE_URL: str = Field(default="sqlite:///./ml_pipeline.db")
    DATABASE_TEST_URL: str = Field(default="sqlite:///./test_ml_pipeline.db")

    # Redis
    REDIS_URL: str = Field(default="redis://localhost:6379/0")
    REDIS_TEST_URL: str = Field(default="redis://localhost:6379/1")

    # Model Configuration
    MODEL_VERSION: str = Field(default="1.0.0")
    MODEL_STORAGE_PATH: str = Field(default="./models")
    RETRAIN_THRESHOLD: float = Field(default=0.1)
    MIN_SAMPLES_FOR_TRAINING: int = Field(default=1000)

    # Logging
    LOG_LEVEL: str = Field(default="INFO")
    LOG_FORMAT: str = Field(default="json")

    # Feature Flags
    ENABLE_CACHING: bool = Field(default=True)
    ENABLE_MONITORING: bool = Field(default=True)
    ENABLE_MODEL_VALIDATION: bool = Field(default=True)

    # CORS
    ALLOWED_HOSTS: List[str] = Field(default=["*"])

    # External Services
    S3_BUCKET_NAME: Optional[str] = Field(default=None)
    AWS_ACCESS_KEY_ID: Optional[str] = Field(default=None)
    AWS_SECRET_ACCESS_KEY: Optional[str] = Field(default=None)
    AWS_REGION: str = Field(default="us-east-1")

    # Monitoring
    PROMETHEUS_PORT: int = Field(default=8001)
    GRAFANA_PORT: int = Field(default=3000)

    class Config:
        """Pydantic configuration."""

        env_file = ".env"
        case_sensitive = True

    @property
    def database_url_sync(self) -> str:
        """Get synchronous database URL."""
        if self.DATABASE_URL.startswith("sqlite"):
            return self.DATABASE_URL
        return self.DATABASE_URL.replace("postgresql://", "postgresql+psycopg2://")

    @property
    def database_url_async(self) -> str:
        """Get asynchronous database URL."""
        if self.DATABASE_URL.startswith("sqlite"):
            return self.DATABASE_URL.replace("sqlite:///", "sqlite+aiosqlite:///")
        return self.DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://")


@lru_cache()
def get_settings() -> Settings:
    """Get cached application settings."""
    return Settings()
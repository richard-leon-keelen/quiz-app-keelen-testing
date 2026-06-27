"""Application configuration."""
import os
from typing import Optional

from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment."""
    DATABASE_URL: str = Field(..., description="PostgreSQL async connection URL")

    model_config = {"extra": "ignore", "env_file": ".env"}


def get_settings() -> Settings:
    """Get application settings."""
    return Settings()

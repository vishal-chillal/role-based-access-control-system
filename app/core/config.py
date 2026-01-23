"""
Configuration settings for the Office Access Control application.

This module defines application-wide settings using Pydantic,
supporting environment variable loading via .env file.
"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Application configuration settings.

    Loads configuration from environment variables or .env file.
    Attributes:
        app_name: Name of the application (default: "Office Access Control").
        environment: Deployment environment (default: "dev").
        database_url: Database connection URL (required).
    """

    app_name: str = "Office Access Control"
    environment: str = "dev"
    database_url: str

    class Config:
        """Pydantic configuration."""

        env_file = ".env"


settings = Settings()

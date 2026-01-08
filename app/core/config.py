"""
Configuration settings for the Office Access Control application.
this module defines application-wide settings using Pydantic.
"""

from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """
    Application configuration settings.
    """
    app_name: str = "Office Access Control"
    environment: str = "dev"
    database_url: str

    class Config:
        env_file = ".env"

settings = Settings()

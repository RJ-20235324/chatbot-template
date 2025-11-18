# backend/app/config.py

from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Ito na yung settings - wag masyado galawin"""


    # APPLICATION SETTINGS
    APP_NAME: str = "Agri-Aid"
    DEBUG: bool = True
    API_HOST: str = ""
    API_PORT: int = 8000


    # OLLAMA CONFIGURATION
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = ""
    OLLAMA_TEMPERATURE: float = 0.7

    # PSA CONFIGURATION
    PSA_BASE_URL: str = "https://openstat.psa.gov.ph"


    # WEATHER CONFIGURATION
    WEATHERAPI_KEY: str = ""
    OPENWEATHER_API_KEY: str = ""
    WEATHER_API_TYPE: str = "weatherapi"



    # CACHE SETTINGS
    CACHE_DIR: str = "./data/cache"
    CACHE_TTL_SECONDS: int = 3600


    # CORS & SECURITY
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8080", "http://127.0.0.1:8000"]

    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "ignore"


settings = Settings()

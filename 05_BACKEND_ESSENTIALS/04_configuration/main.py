from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from functools import lru_cache
from fastapi import FastAPI, Depends

class Settings(BaseSettings):
    # App
    app_name: str = "My API"
    debug: bool = False
    api_version: str = "v1"

    # Database
    database_url: str = "sqlite:///./dev.db"

    # Auth
    secret_key: str = Field(default="dev-secret-change-in-prod", min_length=8)
    access_token_expire_minutes: int = 60

    # Redis (optional)
    redis_url: str = "redis://localhost:6379"

    # Reads from .env file automatically
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

@lru_cache  # Only reads from disk once, then caches
def get_settings() -> Settings:
    return Settings()

app = FastAPI()

@app.get("/config")
def show_config(settings: Settings = Depends(get_settings)):
    # Never expose secrets! This just shows safe fields.
    return {
        "app_name": settings.app_name,
        "debug": settings.debug,
        "api_version": settings.api_version,
        "db_connected": "sqlite" in settings.database_url,
    }

@app.get("/")
def root(settings: Settings = Depends(get_settings)):
    return {"message": f"Welcome to {settings.app_name}"}

# To use: create a .env file with:
# APP_NAME=My Cool API
# DEBUG=true
# SECRET_KEY=my-very-secret-key-here

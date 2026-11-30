from pydantic_settings import BaseSettings, SettingsConfigDict
from os import getenv
from dotenv import load_dotenv

class Settings(BaseSettings):
    app_name: str = "Project Management Platform [API]"
    secret_key: str
    algorithm: str = "HS256"
    token_expiry_minutes: int = 60
    db_url: str = "sqlite:///./app.db"
    cors_origins: str = "http://localhost:5173"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

load_dotenv()
settings = Settings(secret_key=getenv("SECRET_KEY", "None"))
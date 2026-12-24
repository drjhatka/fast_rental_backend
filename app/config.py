import os
from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict


load_dotenv()

DB_HOST =           os.getenv("DB_HOST")
DB_PORT =           os.getenv("DB_PORT")
DB_USER =           os.getenv("DB_USER")
DB_PASSWORD =       os.getenv("DB_PASSWORD")
DB_NAME =           os.getenv("DB_NAME")



if not all([DB_USER, DB_PASSWORD]):
    raise RuntimeError(
        "DB_USER and DB_PASSWORD must be set in .env"
    )

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")
    # Auth
    JWT_SECRET_KEY: str                          # generate: python -c "import secrets; print(secrets.token_urlsafe(64))"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # App
    DB_USER: str
    DB_PORT: int          #  int, so "3306" gets coerced to 3306
    DB_HOST: str
    DB_PASSWORD: str
    DB_NAME: str

settings = Settings()
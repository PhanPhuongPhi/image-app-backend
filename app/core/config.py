from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    PROJECT_NAME: str = "Image To Video Backend"
    VERSION: str = "1.1.0"
    API_V1_STR: str = "/api/v1"

    # Database
    POSTGRES_SERVER: str = "db"
    POSTGRES_PORT: int = 5432
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "secretpassword"
    POSTGRES_DB: str = "itv_db"
    DATABASE_URL: Optional[str] = None

    # Security
    SECRET_KEY: str = "dev_secret_key_itv_app_2026_super_secure_random_hash"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440 # 24 Hours

    # Azure Storage
    AZURE_STORAGE_CONNECTION_STRING: Optional[str] = ""
    AZURE_CONTAINER_NAME: str = "itv-media"

    # Email
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    EMAILS_FROM_EMAIL: str = "noreply@itvapp.com"
    EMAILS_FROM_NAME: str = "Image To Video App"

    # AI Video Service
    AI_VIDEO_API_KEY: Optional[str] = ""
    AI_VIDEO_API_URL: Optional[str] = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    def get_database_url(self) -> str:
        if self.DATABASE_URL:
            return self.DATABASE_URL
        return f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_SERVER}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"

settings = Settings()

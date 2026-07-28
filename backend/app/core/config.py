import os
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    APP_NAME: str = "ResumeForge AI"
    DEBUG: bool = True
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    CORS_ORIGINS: List[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
    ]

    # File Storage Settings
    UPLOAD_DIR: str = "uploads"
    MAX_UPLOAD_SIZE_MB: int = 10
    ALLOWED_EXTENSIONS: set = {".pdf", ".docx"}

    # Database
    DATABASE_URL: str = "sqlite:///./resumeforge.db"

    # ------------------------------------------------------------------ #
    # LLM Provider Settings — all read from backend/.env                  #
    # ------------------------------------------------------------------ #

    # Default / primary provider
    LLM_PROVIDER: str = "gemini"
    DEFAULT_LLM_PROVIDER: str = "gemini"

    # Fallback order (comma-separated): gemini,groq,openrouter
    LLM_FALLBACK_ORDER: str = Field(default="gemini")

    # Request tuning
    LLM_REQUEST_TIMEOUT_SECONDS: int = Field(default=60)
    LLM_MAX_RETRIES: int = Field(default=3)

    # Gemini
    GEMINI_API_KEY: str = Field(default="")
    GEMINI_MODEL: str = Field(default="gemini-3.5-flash")

    # Groq (optional fallback)
    GROQ_API_KEY: str = Field(default="")
    GROQ_MODEL: str = Field(default="")

    # OpenRouter (optional second fallback)
    OPENROUTER_API_KEY: str = Field(default="")
    OPENROUTER_MODEL: str = Field(default="")

    # ------------------------------------------------------------------ #
    # Job Description Constraints                                          #
    # ------------------------------------------------------------------ #
    MIN_JOB_DESC_LENGTH: int = 50
    MAX_JOB_DESC_LENGTH: int = 10000

    # ------------------------------------------------------------------ #
    # Security                                                             #
    # ------------------------------------------------------------------ #
    SECRET_KEY: str = "resume_forge_super_secret_jwt_key_2026_change_in_prod"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()

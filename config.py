"""Application configuration management."""
import os
from functools import lru_cache
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings from environment variables."""

    # Anthropic API
    anthropic_api_key: str = os.getenv("ANTHROPIC_API_KEY", "")
    llm_model: str = os.getenv("LLM_MODEL", "global.anthropic.claude-sonnet-4-6")
    temperature: float = float(os.getenv("TEMPERATURE", "0.3"))
    max_tokens: int = int(os.getenv("MAX_TOKENS", "2000"))

    # Application
    app_env: str = os.getenv("APP_ENV", "development")
    log_level: str = os.getenv("LOG_LEVEL", "INFO")

    # MCP Servers
    applicant_db_port: int = int(os.getenv("APPLICANT_DB_PORT", "8701"))
    risk_rules_db_port: int = int(os.getenv("RISK_RULES_DB_PORT", "8702"))
    decision_synthesis_port: int = int(os.getenv("DECISION_SYNTHESIS_PORT", "8703"))
    notification_system_port: int = int(os.getenv("NOTIFICATION_SYSTEM_PORT", "8704"))

    # FastAPI
    api_host: str = os.getenv("API_HOST", "0.0.0.0")
    api_port: int = int(os.getenv("API_PORT", "8000"))

    # Database
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///data/applications.db")

    # Decision thresholds
    approval_confidence_threshold: float = float(os.getenv("APPROVAL_CONFIDENCE_THRESHOLD", "0.75"))
    review_confidence_threshold: float = float(os.getenv("REVIEW_CONFIDENCE_THRESHOLD", "0.50"))

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()

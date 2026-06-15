"""Application configuration via pydantic-settings."""
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

# Resolve .env relative to the project root (parent of this file's directory),
# so the server can be started from any working directory.
_ENV_FILE = Path(__file__).resolve().parent.parent / ".env"


class Settings(BaseSettings):
    """Central config — all values can be overridden by .env or environment variables."""

    model_config = SettingsConfigDict(env_file=str(_ENV_FILE), env_file_encoding="utf-8", extra="ignore")

    # LLM
    anthropic_api_key: str = ""
    # Heavy reasoning nodes (analyzer, report_generator)
    llm_model_heavy: str = "claude-sonnet-4-6"
    # Fast/cheap nodes (planner, quality_check)
    llm_model_fast: str = "claude-haiku-4-5-20251001"
    llm_max_tokens: int = 4096

    # Database — swap DATABASE_URL to postgresql+asyncpg://... for Postgres
    database_url: str = "sqlite:///./research_copilot.db"

    # Server
    log_level: str = "INFO"
    cors_origins: list[str] = ["http://localhost:5173", "http://localhost:3000"]

    # Workflow
    max_researcher_retries: int = 2


settings = Settings()


def get_api_key() -> str:
    """Read the Anthropic API key directly from .env file at call time.

    This bypasses the cached `settings` singleton and any stale shell env vars,
    ensuring nodes always use whatever key is currently in .env.
    """
    try:
        for line in _ENV_FILE.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("ANTHROPIC_API_KEY="):
                return line.split("=", 1)[1].strip().strip("\"'")
    except Exception:
        pass
    return settings.anthropic_api_key

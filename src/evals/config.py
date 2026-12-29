"""Environment-driven settings."""

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    anthropic_api_key: SecretStr | None = None
    openai_api_key: SecretStr = SecretStr("ollama")
    openai_base_url: str = "http://localhost:11434/v1"
    eval_model: str = "claude-haiku-5-5"
    judge_model: str = "claude-sonnet-5-6"
    concurrency: int = 5

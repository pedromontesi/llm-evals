"""Provider factory."""

from evals.config import Settings
from evals.domain.ports import ModelProvider
from evals.providers.anthropic import AnthropicProvider
from evals.providers.fake import FakeProvider
from evals.providers.openai_compatible import OpenAICompatibleProvider


def build_provider(kind: str, model: str, settings: Settings) -> ModelProvider:
    if kind == "fake":
        return FakeProvider()
    if kind == "openai":
        return OpenAICompatibleProvider(
            model, settings.openai_api_key.get_secret_value(), settings.openai_base_url
        )
    if kind == "anthropic":
        if settings.anthropic_api_key is None:
            raise ValueError("ANTHROPIC_API_KEY is not set (see .env.example)")
        return AnthropicProvider(model, settings.anthropic_api_key.get_secret_value())
    raise ValueError(f"Unknown provider '{kind}'")

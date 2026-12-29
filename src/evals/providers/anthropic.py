"""Adapter for the Anthropic Messages API."""

from anthropic import AsyncAnthropic


class AnthropicProvider:
    def __init__(self, model: str, api_key: str, max_tokens: int = 1024) -> None:
        self.name = model
        self._max_tokens = max_tokens
        # The SDK retries rate limits and transient errors with backoff.
        self._client = AsyncAnthropic(api_key=api_key, max_retries=4, timeout=60)

    async def complete(self, system: str, prompt: str) -> str:
        message = await self._client.messages.create(
            model=self.name,
            max_tokens=self._max_tokens,
            system=system,
            messages=[{"role": "user", "content": prompt}],
        )
        if message.stop_reason == "max_tokens":
            raise RuntimeError("Response truncated: increase max_tokens")
        return "".join(block.text for block in message.content if block.type == "text")

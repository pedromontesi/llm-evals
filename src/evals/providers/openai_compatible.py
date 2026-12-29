"""Adapter for OpenAI-compatible APIs."""

from openai import AsyncOpenAI


class OpenAICompatibleProvider:
    def __init__(self, model: str, api_key: str, base_url: str) -> None:
        self.name = model
        self._client = AsyncOpenAI(api_key=api_key, base_url=base_url, max_retries=4, timeout=60)

    async def complete(self, system: str, prompt: str) -> str:
        response = await self._client.chat.completions.create(
            model=self.name,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
        )
        return response.choices[0].message.content or ""

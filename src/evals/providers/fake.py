"""Offline provider for tests and dry runs. It does not measure quality."""


class FakeProvider:
    name = "fake"

    async def complete(self, system: str, prompt: str) -> str:
        if "JSON" in system:
            return '{"score": 1.0, "reason": "fake judge"}'
        return "Você tem 7 dias para pedir o reembolso."

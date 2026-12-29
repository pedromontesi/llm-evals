"""Ports: the contracts that adapters must implement."""

from typing import Protocol

from evals.domain.models import EvalCase, Grade


class ModelProvider(Protocol):
    name: str

    async def complete(self, system: str, prompt: str) -> str: ...


class Grader(Protocol):
    async def grade(self, case: EvalCase, output: str) -> Grade: ...

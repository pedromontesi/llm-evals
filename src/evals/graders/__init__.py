"""Grader registry (Strategy + Factory). Add a grader by decorating its builder."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from evals.domain.models import GraderSpec
from evals.domain.ports import Grader, ModelProvider


@dataclass(frozen=True)
class GraderContext:
    judge: ModelProvider
    judge_prompt: str


Builder = Callable[[GraderContext, dict[str, Any]], Grader]
_REGISTRY: dict[str, Builder] = {}


def register(name: str) -> Callable[[Builder], Builder]:
    def decorator(builder: Builder) -> Builder:
        _REGISTRY[name] = builder
        return builder

    return decorator


def build_grader(spec: GraderSpec, context: GraderContext) -> Grader:
    if spec.type not in _REGISTRY:
        raise ValueError(f"Unknown grader '{spec.type}'. Available: {sorted(_REGISTRY)}")
    return _REGISTRY[spec.type](context, spec.options)


from evals.graders import deterministic, llm_judge  # noqa: E402,F401  (self-registration)

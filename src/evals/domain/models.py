"""Core domain models. No I/O and no vendor code here."""

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class EvalCase(Frozen):
    id: str
    input: str
    expected: str
    tags: list[str] = Field(default_factory=list)


class GraderSpec(Frozen):
    type: str
    options: dict[str, Any] = Field(default_factory=dict)


class Suite(Frozen):
    name: str
    dataset: str
    system_prompt: str
    graders: list[GraderSpec] = Field(min_length=1)
    pass_threshold: float = Field(default=0.8, ge=0, le=1)


class Grade(Frozen):
    grader: str
    score: float = Field(ge=0, le=1)
    passed: bool
    reason: str = ""


class CaseResult(Frozen):
    case_id: str
    output: str = ""
    grades: list[Grade] = Field(default_factory=list)
    latency_ms: float = 0
    error: str | None = None

    @property
    def passed(self) -> bool:
        return self.error is None and bool(self.grades) and all(g.passed for g in self.grades)


class Report(Frozen):
    suite: str
    model: str
    pass_threshold: float
    results: list[CaseResult]

    @property
    def pass_rate(self) -> float:
        return sum(r.passed for r in self.results) / len(self.results) if self.results else 0.0

    @property
    def succeeded(self) -> bool:
        return self.pass_rate >= self.pass_threshold

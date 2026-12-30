"""Core domain models. No I/O and no vendor code here."""

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class EvalCase(Frozen):
    id: str
    input: str
    reference: str  # the ideal answer
    criteria: list[str] = Field(default_factory=list)  # rules the judge must check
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
    repetitions: int = Field(default=1, ge=1)


class Grade(Frozen):
    grader: str
    score: float = Field(ge=0, le=1)
    passed: bool
    reason: str = ""


class CaseResult(Frozen):
    case_id: str
    attempt: int = 1
    output: str = ""
    grades: list[Grade] = Field(default_factory=list)
    latency_ms: float = 0
    error: str | None = None

    @property
    def passed(self) -> bool:
        return self.error is None and bool(self.grades) and all(g.passed for g in self.grades)


class RunMetadata(Frozen):
    """Everything needed to explain why two runs differ."""

    created_at: str
    provider: str
    model: str
    judge_model: str
    repetitions: int
    git_commit: str | None = None
    fingerprints: dict[str, str] = Field(default_factory=dict)


class CaseSummary(Frozen):
    case_id: str
    passes: int
    attempts: int

    @property
    def flaky(self) -> bool:
        return 0 < self.passes < self.attempts


class Report(Frozen):
    suite: str
    model: str
    pass_threshold: float
    results: list[CaseResult]
    metadata: RunMetadata | None = None

    @property
    def pass_rate(self) -> float:
        return sum(r.passed for r in self.results) / len(self.results) if self.results else 0.0

    @property
    def succeeded(self) -> bool:
        return self.pass_rate >= self.pass_threshold

    @property
    def summaries(self) -> list[CaseSummary]:
        grouped: dict[str, list[bool]] = {}
        for result in self.results:
            grouped.setdefault(result.case_id, []).append(result.passed)
        return [
            CaseSummary(case_id=case_id, passes=sum(runs), attempts=len(runs))
            for case_id, runs in grouped.items()
        ]


class CalibrationSample(Frozen):
    """An answer already judged by a human."""

    id: str
    case_id: str
    output: str
    human_passed: bool


class CalibrationResult(Frozen):
    total: int
    false_passes: list[str]  # judge approved, human rejected
    false_fails: list[str]  # judge rejected, human approved

    @property
    def agreement(self) -> float:
        wrong = len(self.false_passes) + len(self.false_fails)
        return (self.total - wrong) / self.total if self.total else 0.0

"""Cheap, reproducible graders."""

from typing import Any

from evals.domain.models import EvalCase, Grade
from evals.graders import GraderContext, register


class ContainsGrader:
    """Passes when the reference text appears in the output (case-insensitive)."""

    async def grade(self, case: EvalCase, output: str) -> Grade:
        passed = case.reference.casefold() in output.casefold()
        reason = "" if passed else f"missing '{case.reference}'"
        return Grade(grader="contains", score=float(passed), passed=passed, reason=reason)


class MaxLengthGrader:
    def __init__(self, max_chars: int) -> None:
        self._max_chars = max_chars

    async def grade(self, case: EvalCase, output: str) -> Grade:
        passed = len(output) <= self._max_chars
        reason = f"{len(output)}/{self._max_chars} chars"
        return Grade(grader="max_length", score=float(passed), passed=passed, reason=reason)


@register("contains")
def _contains(context: GraderContext, options: dict[str, Any]) -> ContainsGrader:
    return ContainsGrader()


@register("max_length")
def _max_length(context: GraderContext, options: dict[str, Any]) -> MaxLengthGrader:
    return MaxLengthGrader(**options)

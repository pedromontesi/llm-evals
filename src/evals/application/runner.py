"""Use case: run every case of a suite with bounded concurrency."""

import asyncio
import time
from collections.abc import Sequence

from evals.domain.models import CaseResult, EvalCase, Report, Suite
from evals.domain.ports import Grader, ModelProvider


class EvalRunner:
    def __init__(
        self, provider: ModelProvider, graders: Sequence[Grader], concurrency: int = 5
    ) -> None:
        self._provider = provider
        self._graders = graders
        self._limit = asyncio.Semaphore(concurrency)

    async def run(self, suite: Suite, system: str, cases: Sequence[EvalCase]) -> Report:
        results = await asyncio.gather(
            *(
                self._run_case(system, case, attempt)
                for case in cases
                for attempt in range(1, suite.repetitions + 1)
            )
        )
        return Report(
            suite=suite.name,
            model=self._provider.name,
            pass_threshold=suite.pass_threshold,
            results=results,
        )

    async def _run_case(self, system: str, case: EvalCase, attempt: int) -> CaseResult:
        async with self._limit:
            started = time.perf_counter()
            output = ""
            try:
                output = await self._provider.complete(system, case.input)
                latency = (time.perf_counter() - started) * 1000
                grades = [await grader.grade(case, output) for grader in self._graders]
            except Exception as error:  # one broken case must not abort the whole run
                return CaseResult(
                    case_id=case.id,
                    attempt=attempt,
                    output=output,
                    error=f"{type(error).__name__}: {error}",
                )
            return CaseResult(
                case_id=case.id,
                attempt=attempt,
                output=output,
                grades=grades,
                latency_ms=latency,
            )

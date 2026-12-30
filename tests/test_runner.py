import asyncio

from evals.application.runner import EvalRunner
from evals.domain.models import EvalCase, GraderSpec, Suite
from evals.graders.deterministic import ContainsGrader

SUITE = Suite(name="t", dataset="d", system_prompt="s", graders=[GraderSpec(type="contains")])


class StubProvider:
    name = "stub"

    async def complete(self, system: str, prompt: str) -> str:
        if prompt == "boom":
            raise TimeoutError("slow")
        return "Answer: 42"


def test_scores_cases_and_isolates_failures() -> None:
    cases = [
        EvalCase(id="ok", input="q", reference="42"),
        EvalCase(id="wrong", input="q", reference="7"),
        EvalCase(id="error", input="boom", reference="42"),
    ]
    runner = EvalRunner(StubProvider(), [ContainsGrader()])

    report = asyncio.run(runner.run(SUITE, "system", cases))

    assert [r.passed for r in report.results] == [True, False, False]
    assert report.results[2].error == "TimeoutError: slow"
    assert not report.succeeded


class AlternatingProvider:
    name = "alternating"

    def __init__(self) -> None:
        self._calls = 0

    async def complete(self, system: str, prompt: str) -> str:
        self._calls += 1
        return "42" if self._calls % 2 else "no"


def test_repetitions_detect_flaky_cases() -> None:
    suite = SUITE.model_copy(update={"repetitions": 4})
    runner = EvalRunner(AlternatingProvider(), [ContainsGrader()], concurrency=1)

    report = asyncio.run(runner.run(suite, "system", [EvalCase(id="a", input="q", reference="42")]))

    assert [r.attempt for r in report.results] == [1, 2, 3, 4]
    assert report.summaries[0].passes == 2
    assert report.summaries[0].flaky
    assert report.pass_rate == 0.5

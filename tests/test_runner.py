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
        EvalCase(id="ok", input="q", expected="42"),
        EvalCase(id="wrong", input="q", expected="7"),
        EvalCase(id="error", input="boom", expected="42"),
    ]
    runner = EvalRunner(StubProvider(), [ContainsGrader()])

    report = asyncio.run(runner.run(SUITE, "system", cases))

    assert [r.passed for r in report.results] == [True, False, False]
    assert report.results[2].error == "TimeoutError: slow"
    assert not report.succeeded

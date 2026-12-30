import asyncio
import json

import pytest

from evals.application.calibration import calibrate
from evals.domain.models import CalibrationSample, EvalCase
from evals.graders.llm_judge import LlmJudgeGrader

CASE = EvalCase(id="a", input="q", reference="r", criteria=["rule"])


class Judge:
    name = "judge"

    def __init__(self, reply: str | None = None) -> None:
        self._reply = reply
        self.payload: dict[str, object] = {}

    async def complete(self, system: str, prompt: str) -> str:
        self.payload = json.loads(prompt)
        if self._reply is not None:
            return self._reply
        score = 1.0 if self.payload["resposta"] == "good" else 0.0
        return json.dumps({"score": score})


def test_judge_receives_reference_and_criteria() -> None:
    judge = Judge('Result: {"score": 0.7, "reason": "ok"}')

    grade = asyncio.run(LlmJudgeGrader(judge, "p").grade(CASE, "out"))

    assert grade.passed
    assert judge.payload["referencia"] == "r"
    assert judge.payload["criterios"] == ["rule"]


def test_judge_rejects_reply_without_json() -> None:
    with pytest.raises(ValueError, match="did not return JSON"):
        asyncio.run(LlmJudgeGrader(Judge("sure!"), "p").grade(CASE, "out"))


def test_calibration_splits_disagreements() -> None:
    samples = [
        CalibrationSample(id="agree", case_id="a", output="good", human_passed=True),
        CalibrationSample(id="lenient", case_id="a", output="good", human_passed=False),
        CalibrationSample(id="strict", case_id="a", output="bad", human_passed=True),
    ]

    result = asyncio.run(calibrate(LlmJudgeGrader(Judge(), "p"), [CASE], samples))

    assert result.false_passes == ["lenient"]
    assert result.false_fails == ["strict"]
    assert result.agreement == pytest.approx(1 / 3)

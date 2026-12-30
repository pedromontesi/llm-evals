"""Uses a second model to score open-ended answers."""

import json
from typing import Any

from evals.domain.models import EvalCase, Grade
from evals.domain.ports import ModelProvider
from evals.graders import GraderContext, register


class LlmJudgeGrader:
    def __init__(self, judge: ModelProvider, prompt: str, min_score: float = 0.7) -> None:
        self._judge = judge
        self._prompt = prompt
        self._min_score = min_score

    async def grade(self, case: EvalCase, output: str) -> Grade:
        payload = json.dumps(
            {
                "pergunta": case.input,
                "referencia": case.reference,
                "criterios": case.criteria,
                "resposta": output,
            },
            ensure_ascii=False,
        )
        verdict = self._parse(await self._judge.complete(self._prompt, payload))
        score = float(verdict["score"])
        return Grade(
            grader="llm_judge",
            score=score,
            passed=score >= self._min_score,
            reason=str(verdict.get("reason", "")),
        )

    @staticmethod
    def _parse(text: str) -> dict[str, Any]:
        start, end = text.find("{"), text.rfind("}")
        if start == -1 or end == -1:
            raise ValueError(f"Judge did not return JSON: {text[:80]!r}")
        parsed: dict[str, Any] = json.loads(text[start : end + 1])
        return parsed


@register("llm_judge")
def _llm_judge(context: GraderContext, options: dict[str, Any]) -> LlmJudgeGrader:
    return LlmJudgeGrader(context.judge, context.judge_prompt, **options)

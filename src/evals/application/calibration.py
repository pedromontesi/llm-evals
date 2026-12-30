"""Use case: measure how often the judge agrees with a human."""

from collections.abc import Sequence

from evals.domain.models import CalibrationResult, CalibrationSample, EvalCase
from evals.domain.ports import Grader


async def calibrate(
    grader: Grader, cases: Sequence[EvalCase], samples: Sequence[CalibrationSample]
) -> CalibrationResult:
    by_id = {case.id: case for case in cases}
    unknown = sorted({s.case_id for s in samples} - by_id.keys())
    if unknown:
        raise ValueError(f"Calibration samples point to unknown cases: {unknown}")

    false_passes: list[str] = []
    false_fails: list[str] = []
    for sample in samples:  # sequential on purpose, to respect free tier limits
        grade = await grader.grade(by_id[sample.case_id], sample.output)
        if grade.passed and not sample.human_passed:
            false_passes.append(sample.id)
        elif sample.human_passed and not grade.passed:
            false_fails.append(sample.id)
    return CalibrationResult(total=len(samples), false_passes=false_passes, false_fails=false_fails)

"""Reads suites (TOML), datasets (JSONL) and prompts from disk."""

import tomllib
from pathlib import Path

from evals.domain.models import CalibrationSample, EvalCase, Suite


def load_suite(path: Path) -> Suite:
    with path.open("rb") as file:
        return Suite.model_validate(tomllib.load(file))


def load_cases(path: Path) -> list[EvalCase]:
    lines = path.read_text(encoding="utf-8").splitlines()
    cases = [EvalCase.model_validate_json(line) for line in lines if line.strip()]
    if len({case.id for case in cases}) != len(cases):
        raise ValueError(f"Duplicate case ids in {path}")
    return cases


def load_samples(path: Path) -> list[CalibrationSample]:
    lines = path.read_text(encoding="utf-8").splitlines()
    return [CalibrationSample.model_validate_json(line) for line in lines if line.strip()]

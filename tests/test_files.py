from pathlib import Path

import pytest

from evals.infrastructure.loaders import load_cases, load_samples, load_suite
from evals.infrastructure.metadata import fingerprint

ROOT = Path(__file__).parents[1]


def test_project_files_are_consistent() -> None:
    suite = load_suite(ROOT / "suites/customer_support.toml")
    case_ids = {case.id for case in load_cases(ROOT / suite.dataset)}
    samples = load_samples(ROOT / "datasets/customer_support.calibration.jsonl")

    assert {sample.case_id for sample in samples} <= case_ids
    assert {sample.human_passed for sample in samples} == {True, False}


def test_duplicate_case_ids_are_rejected(tmp_path: Path) -> None:
    path = tmp_path / "cases.jsonl"
    path.write_text('{"id": "a", "input": "q", "reference": "r"}\n' * 2, encoding="utf-8")

    with pytest.raises(ValueError, match="Duplicate"):
        load_cases(path)


def test_fingerprint_changes_with_content(tmp_path: Path) -> None:
    path = tmp_path / "prompt.txt"
    path.write_text("one", encoding="utf-8")
    before = fingerprint(path)
    path.write_text("two", encoding="utf-8")

    assert fingerprint(path) != before

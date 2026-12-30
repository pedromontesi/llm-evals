"""Console and JSON outputs."""

import json
from datetime import UTC, datetime
from pathlib import Path

from rich.console import Console
from rich.markup import escape
from rich.table import Table

from evals.domain.models import Report


def print_report(report: Report) -> None:
    table = Table(title=f"{report.suite} ({report.model})")
    for column in ("case", "status", "passes", "latency", "details"):
        table.add_column(column)
    for summary in report.summaries:
        runs = [r for r in report.results if r.case_id == summary.case_id]
        failures = [
            r.error or "; ".join(f"{g.grader}: {g.reason}" for g in r.grades if not g.passed)
            for r in runs
            if not r.passed
        ]
        if summary.flaky:
            status = "[yellow]FLAKY[/]"
        else:
            status = "[green]PASS[/]" if summary.passes else "[red]FAIL[/]"
        latency = sum(r.latency_ms for r in runs) / len(runs)
        table.add_row(
            summary.case_id,
            status,
            f"{summary.passes}/{summary.attempts}",
            f"{latency:.0f} ms",
            escape(failures[0] if failures else ""),
        )
    console = Console()
    console.print(table)
    console.print(f"Pass rate: {report.pass_rate:.0%} (threshold {report.pass_threshold:.0%})")


def save_report(report: Report, directory: Path) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{report.suite}-{datetime.now(UTC):%Y%m%dT%H%M%S%fZ}.json"
    data = report.model_dump() | {
        "pass_rate": report.pass_rate,
        "summaries": [s.model_dump() | {"flaky": s.flaky} for s in report.summaries],
    }
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return path

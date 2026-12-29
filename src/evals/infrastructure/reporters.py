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
    for column in ("case", "status", "latency", "details"):
        table.add_column(column)
    for result in report.results:
        details = result.error or "; ".join(
            f"{g.grader}: {g.reason}" for g in result.grades if not g.passed
        )
        status = "[green]PASS[/]" if result.passed else "[red]FAIL[/]"
        table.add_row(result.case_id, status, f"{result.latency_ms:.0f} ms", escape(details))
    console = Console()
    console.print(table)
    console.print(f"Pass rate: {report.pass_rate:.0%} (threshold {report.pass_threshold:.0%})")


def save_report(report: Report, directory: Path) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{report.suite}-{datetime.now(UTC):%Y%m%dT%H%M%S%fZ}.json"
    data = report.model_dump() | {"pass_rate": report.pass_rate}
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return path

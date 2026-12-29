"""Command line entry point and composition root."""

import asyncio
from pathlib import Path
from typing import Annotated

import typer

from evals.application.runner import EvalRunner
from evals.config import Settings
from evals.graders import GraderContext, build_grader
from evals.infrastructure.loaders import load_cases, load_suite
from evals.infrastructure.reporters import print_report, save_report
from evals.providers import build_provider

app = typer.Typer(no_args_is_help=True)


@app.callback()
def main() -> None:
    """LLM evaluation framework."""


@app.command()
def run(
    suite_path: Path,
    provider: Annotated[str, typer.Option(help="anthropic or fake")] = "anthropic",
    model: Annotated[str | None, typer.Option(help="Overrides EVAL_MODEL")] = None,
    output: Path = Path("reports"),
) -> None:
    """Run a suite. Exit code 1 means it is below the threshold."""
    settings = Settings()
    suite = load_suite(suite_path)
    # Paths inside a suite are relative to the project root (the working directory).
    context = GraderContext(
        judge=build_provider(provider, settings.judge_model, settings),
        judge_prompt=Path("prompts/judge.txt").read_text(encoding="utf-8"),
    )
    runner = EvalRunner(
        provider=build_provider(provider, model or settings.eval_model, settings),
        graders=[build_grader(spec, context) for spec in suite.graders],
        concurrency=settings.concurrency,
    )
    system = Path(suite.system_prompt).read_text(encoding="utf-8")
    report = asyncio.run(runner.run(suite, system, load_cases(Path(suite.dataset))))
    print_report(report)
    typer.echo(f"Report: {save_report(report, output)}")
    raise typer.Exit(0 if report.succeeded else 1)

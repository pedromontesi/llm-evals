"""Command line entry point and composition root."""

import asyncio
from datetime import UTC, datetime
from pathlib import Path
from typing import Annotated

import typer

from evals.application.calibration import calibrate as run_calibration
from evals.application.runner import EvalRunner
from evals.config import Settings
from evals.domain.models import GraderSpec, RunMetadata
from evals.graders import GraderContext, build_grader
from evals.infrastructure.loaders import load_cases, load_samples, load_suite
from evals.infrastructure.metadata import fingerprints, git_commit
from evals.infrastructure.reporters import print_report, save_report
from evals.providers import build_provider

app = typer.Typer(no_args_is_help=True)
JUDGE_PROMPT = Path("prompts/judge.txt")


@app.callback()
def main() -> None:
    """LLM evaluation framework."""


@app.command()
def run(
    suite_path: Path,
    provider: Annotated[str, typer.Option(help="anthropic, openai or fake")] = "anthropic",
    model: Annotated[str | None, typer.Option(help="Overrides EVAL_MODEL")] = None,
    output: Path = Path("reports"),
    repetitions: Annotated[int | None, typer.Option(min=1, help="Runs per case")] = None,
) -> None:
    """Run a suite. Exit code 1 means it is below the threshold."""
    settings = Settings()
    suite = load_suite(suite_path)
    if repetitions is not None:
        suite = suite.model_copy(update={"repetitions": repetitions})
    target = model or settings.eval_model
    # Paths inside a suite are relative to the project root (the working directory).
    context = GraderContext(
        judge=build_provider(provider, settings.judge_model, settings),
        judge_prompt=JUDGE_PROMPT.read_text(encoding="utf-8"),
    )
    runner = EvalRunner(
        provider=build_provider(provider, target, settings),
        graders=[build_grader(spec, context) for spec in suite.graders],
        concurrency=settings.concurrency,
    )
    system = Path(suite.system_prompt).read_text(encoding="utf-8")
    report = asyncio.run(runner.run(suite, system, load_cases(Path(suite.dataset))))
    metadata = RunMetadata(
        created_at=datetime.now(UTC).isoformat(),
        provider=provider,
        model=report.model,
        judge_model=context.judge.name,
        repetitions=suite.repetitions,
        git_commit=git_commit(),
        fingerprints=fingerprints(
            {
                "suite": suite_path,
                "dataset": Path(suite.dataset),
                "system_prompt": Path(suite.system_prompt),
                "judge_prompt": JUDGE_PROMPT,
            }
        ),
    )
    report = report.model_copy(update={"metadata": metadata})
    print_report(report)
    typer.echo(f"Report: {save_report(report, output)}")
    raise typer.Exit(0 if report.succeeded else 1)


@app.command()
def calibrate(
    suite_path: Path,
    samples_path: Path,
    provider: Annotated[str, typer.Option(help="anthropic, openai or fake")] = "anthropic",
    min_agreement: float = 0.9,
) -> None:
    """Compare the LLM judge with human labels. Exit code 1 means low agreement."""
    settings = Settings()
    suite = load_suite(suite_path)
    spec = next((g for g in suite.graders if g.type == "llm_judge"), GraderSpec(type="llm_judge"))
    context = GraderContext(
        judge=build_provider(provider, settings.judge_model, settings),
        judge_prompt=JUDGE_PROMPT.read_text(encoding="utf-8"),
    )
    result = asyncio.run(
        run_calibration(
            build_grader(spec, context),
            load_cases(Path(suite.dataset)),
            load_samples(samples_path),
        )
    )
    typer.echo(f"Judge: {context.judge.name}")
    typer.echo(f"Agreement: {result.agreement:.0%} ({result.total} samples)")
    typer.echo(f"False passes: {', '.join(result.false_passes) or '-'}")
    typer.echo(f"False fails: {', '.join(result.false_fails) or '-'}")
    raise typer.Exit(0 if result.agreement >= min_agreement else 1)

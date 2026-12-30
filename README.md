# llm-evals

LLM evaluation framework. Code is in English; content sent to the model is in Portuguese.

## Quick start
```bash
uv sync
uv run evals run suites/customer_support.toml --provider fake   # offline dry run
cp .env.example .env   # add your ANTHROPIC_API_KEY
uv run evals run suites/customer_support.toml
```
The fake provider always returns the same answer: it checks the wiring, not quality.

## Architecture (Ports and Adapters)
| Path | Role |
|---|---|
| `domain/` | Models and ports, no I/O |
| `application/` | `EvalRunner` use case |
| `providers/` | Model adapters (Factory) |
| `graders/` | Scoring strategies (Strategy + Registry) |
| `infrastructure/` | Loaders and reporters |
| `cli.py` | Composition root |

## Extending
- New suite: add a JSONL dataset, a prompt and a TOML file in `suites/`.
- New grader: implement `grade()`, decorate its builder with `@register`, import the module.
- New provider: implement `complete()` and add it to `build_provider`.

## Quality
```bash
uv run ruff check . && uv run mypy src && uv run pytest
```
Exit code 1 means the pass rate is below `pass_threshold`, so it can gate a pipeline.

## Cases
`reference` is the ideal answer; `criteria` are mandatory rules for the judge.

## Repetitions
Set `repetitions` in the suite or pass `--repetitions`. A case with mixed results is `FLAKY`.

## Judge calibration
```bash
uv run evals calibrate suites/customer_support.toml datasets/customer_support.calibration.jsonl --provider openai
```
`human_passed` labels are the ground truth: review them before trusting the agreement.

## Run metadata
Each report stores models, repetitions, git commit and file fingerprints.

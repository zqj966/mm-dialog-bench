from __future__ import annotations

from pathlib import Path

import typer
from rich.console import Console

from .adapters import make_adapter
from .io import load_examples, read_jsonl
from .runner import run_adapter
from .scoring import score_dataset

app = typer.Typer(help="Run small multimodal dialogue evaluations")
console = Console()


@app.command()
def validate(dataset: Path) -> None:
    examples = load_examples(dataset)
    console.print(f"[green]ok[/green] {len(examples)} examples")


@app.command()
def run(dataset: Path, adapter: str = "echo", out: Path = Path("outputs/predictions.jsonl")) -> None:
    examples = load_examples(dataset)
    model = make_adapter(adapter)
    rows = run_adapter(examples, model, out)
    console.print(f"wrote {len(rows)} predictions to {out}")


@app.command()
def score(dataset: Path, predictions: Path, report: Path = Path("outputs/report.md")) -> None:
    examples = load_examples(dataset)
    pred_rows = read_jsonl(predictions)
    pred_map = {row["id"]: row.get("prediction", "") for row in pred_rows}
    summary = score_dataset(examples, pred_map)
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(summary.to_markdown(), encoding="utf-8")
    console.print(summary.to_markdown())

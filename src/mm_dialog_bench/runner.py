from __future__ import annotations

from pathlib import Path

from .adapters import ModelAdapter
from .io import write_jsonl
from .schema import DialogExample


def run_adapter(examples: list[DialogExample], adapter: ModelAdapter, out_path: str | Path) -> list[dict]:
    rows: list[dict] = []
    for example in examples:
        prediction = adapter.generate(example)
        rows.append({"id": example.id, "prediction": prediction, "adapter": adapter.name})
    write_jsonl(out_path, rows)
    return rows

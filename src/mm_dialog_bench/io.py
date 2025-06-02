from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable

from .schema import DialogExample, ensure_unique_ids


def read_jsonl(path: str | Path) -> list[dict]:
    records: list[dict] = []
    with Path(path).open("r", encoding="utf-8") as handle:
        for line_no, line in enumerate(handle, 1):
            line = line.strip()
            if not line:
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError(f"invalid JSON on line {line_no}: {exc}") from exc
    return records


def load_examples(path: str | Path) -> list[DialogExample]:
    examples = [DialogExample.model_validate(obj) for obj in read_jsonl(path)]
    ensure_unique_ids(examples)
    return examples


def write_jsonl(path: str | Path, rows: Iterable[dict]) -> None:
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")

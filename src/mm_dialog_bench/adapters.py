from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from .prompts import build_dialog_prompt
from .schema import DialogExample


class ModelAdapter(Protocol):
    name: str

    def generate(self, example: DialogExample) -> str:
        ...


@dataclass
class EchoAdapter:
    """Baseline adapter that returns the final user question.

    Useful for smoke tests because it exercises the full runner without using
    network calls or model weights.
    """

    name: str = "echo"

    def generate(self, example: DialogExample) -> str:
        return example.latest_user_question()


@dataclass
class OracleAdapter:
    """Adapter that emits the gold answer, for pipeline sanity checks."""

    name: str = "oracle"

    def generate(self, example: DialogExample) -> str:
        return example.accepted_answers()[0]


@dataclass
class PromptDumpAdapter:
    name: str = "prompt-dump"

    def generate(self, example: DialogExample) -> str:
        return build_dialog_prompt(example, include_answer_hint=True)


def make_adapter(name: str) -> ModelAdapter:
    table: dict[str, ModelAdapter] = {
        "echo": EchoAdapter(),
        "oracle": OracleAdapter(),
        "prompt-dump": PromptDumpAdapter(),
    }
    try:
        return table[name]
    except KeyError as exc:
        known = ", ".join(sorted(table))
        raise ValueError(f"unknown adapter {name!r}; available: {known}") from exc

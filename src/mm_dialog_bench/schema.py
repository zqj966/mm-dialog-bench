from __future__ import annotations

from pathlib import Path
from typing import Iterable, Literal

from pydantic import BaseModel, Field, field_validator


Role = Literal["system", "user", "assistant"]


class DialogTurn(BaseModel):
    role: Role
    text: str = Field(min_length=1)

    @field_validator("text")
    @classmethod
    def strip_text(cls, value: str) -> str:
        return value.strip()


class DialogExample(BaseModel):
    id: str = Field(min_length=1)
    image: str | None = None
    turns: list[DialogTurn] = Field(min_length=1)
    answer: str | list[str]
    tags: list[str] = Field(default_factory=list)
    negatives: list[str] = Field(default_factory=list)
    metadata: dict[str, str | int | float | bool] = Field(default_factory=dict)

    @field_validator("id")
    @classmethod
    def id_no_space(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("id cannot be empty")
        if any(ch.isspace() for ch in value):
            raise ValueError("id should not contain whitespace")
        return value

    def accepted_answers(self) -> list[str]:
        if isinstance(self.answer, str):
            return [self.answer]
        return list(self.answer)

    def latest_user_question(self) -> str:
        for turn in reversed(self.turns):
            if turn.role == "user":
                return turn.text
        return self.turns[-1].text


def ensure_unique_ids(examples: Iterable[DialogExample]) -> None:
    seen: set[str] = set()
    for example in examples:
        if example.id in seen:
            raise ValueError(f"duplicate example id: {example.id}")
        seen.add(example.id)


def resolve_image_path(example: DialogExample, dataset_path: Path) -> Path | None:
    if not example.image:
        return None
    image_path = Path(example.image)
    if image_path.is_absolute():
        return image_path
    return dataset_path.parent / image_path

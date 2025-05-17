from __future__ import annotations

import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from statistics import mean

from .schema import DialogExample

_WORD_RE = re.compile(r"[\w']+", flags=re.UNICODE)


def normalize(text: str) -> str:
    text = text.casefold().strip()
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"^[\W_]+|[\W_]+$", "", text)
    return text


def token_f1(reference: str, candidate: str) -> float:
    ref = Counter(_WORD_RE.findall(normalize(reference)))
    cand = Counter(_WORD_RE.findall(normalize(candidate)))
    if not ref and not cand:
        return 1.0
    if not ref or not cand:
        return 0.0
    overlap = sum((ref & cand).values())
    if overlap == 0:
        return 0.0
    precision = overlap / sum(cand.values())
    recall = overlap / sum(ref.values())
    return 2 * precision * recall / (precision + recall)


def best_answer_score(answers: list[str], prediction: str) -> tuple[bool, float]:
    norm_pred = normalize(prediction)
    exact = any(normalize(ans) == norm_pred for ans in answers)
    f1 = max((token_f1(ans, prediction) for ans in answers), default=0.0)
    return exact, f1


def is_contradiction(example: DialogExample, prediction: str) -> bool:
    norm_pred = normalize(prediction)
    return any(normalize(neg) == norm_pred for neg in example.negatives)


@dataclass
class ScoreSummary:
    total: int
    exact_match: float
    token_f1: float
    contradiction_rate: float
    by_tag: dict[str, dict[str, float]]

    def to_markdown(self) -> str:
        lines = [
            "# Evaluation Report",
            "",
            f"Total examples: **{self.total}**",
            "",
            "| Metric | Value |",
            "|---|---:|",
            f"| Exact match | {self.exact_match:.3f} |",
            f"| Token F1 | {self.token_f1:.3f} |",
            f"| Contradiction rate | {self.contradiction_rate:.3f} |",
            "",
        ]
        if self.by_tag:
            lines.extend(["## Breakdown by tag", "", "| Tag | Count | EM | F1 |", "|---|---:|---:|---:|"])
            for tag, row in sorted(self.by_tag.items()):
                lines.append(f"| {tag} | {int(row['count'])} | {row['exact_match']:.3f} | {row['token_f1']:.3f} |")
        return "\n".join(lines) + "\n"


def score_dataset(examples: list[DialogExample], predictions: dict[str, str]) -> ScoreSummary:
    rows: list[dict] = []
    tag_rows: dict[str, list[dict]] = defaultdict(list)
    for example in examples:
        pred = predictions.get(example.id, "")
        exact, f1 = best_answer_score(example.accepted_answers(), pred)
        row = {"exact": float(exact), "f1": f1, "contradiction": float(is_contradiction(example, pred))}
        rows.append(row)
        for tag in example.tags or ["untagged"]:
            tag_rows[tag].append(row)

    if not rows:
        return ScoreSummary(0, 0.0, 0.0, 0.0, {})

    by_tag = {
        tag: {
            "count": float(len(items)),
            "exact_match": mean(item["exact"] for item in items),
            "token_f1": mean(item["f1"] for item in items),
        }
        for tag, items in tag_rows.items()
    }
    return ScoreSummary(
        total=len(rows),
        exact_match=mean(row["exact"] for row in rows),
        token_f1=mean(row["f1"] for row in rows),
        contradiction_rate=mean(row["contradiction"] for row in rows),
        by_tag=by_tag,
    )

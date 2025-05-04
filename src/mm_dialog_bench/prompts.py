from __future__ import annotations

from .schema import DialogExample


DEFAULT_SYSTEM_PROMPT = (
    "You are evaluating an image-grounded conversation. "
    "Answer the final user question using only visual evidence and dialogue context."
)


def build_dialog_prompt(example: DialogExample, include_answer_hint: bool = False) -> str:
    parts = [f"System: {DEFAULT_SYSTEM_PROMPT}"]
    if example.image:
        parts.append(f"Image: {example.image}")
    for turn in example.turns:
        parts.append(f"{turn.role.title()}: {turn.text}")
    if include_answer_hint:
        parts.append("Answer with a short phrase. If the image does not contain enough evidence, say 'not enough information'.")
    return "
".join(parts)


def build_pairwise_judge_prompt(question: str, reference: str, candidate: str) -> str:
    return (
        "Judge whether the candidate answer is semantically equivalent to the reference.
"
        f"Question: {question}
"
        f"Reference: {reference}
"
        f"Candidate: {candidate}
"
        "Return yes or no with one short reason."
    )

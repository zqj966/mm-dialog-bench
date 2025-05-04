"""Utilities for small multimodal dialogue evaluations."""

from .schema import DialogExample, DialogTurn
from .scoring import ScoreSummary, score_dataset

__all__ = ["DialogExample", "DialogTurn", "ScoreSummary", "score_dataset"]
__version__ = "0.1.0"

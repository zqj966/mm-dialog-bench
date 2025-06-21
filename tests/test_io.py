from pathlib import Path

from mm_dialog_bench.io import load_examples


def test_load_examples():
    dataset = Path(__file__).resolve().parents[1] / "examples" / "tiny_dialogs.jsonl"
    examples = load_examples(dataset)
    assert len(examples) == 2
    assert examples[0].latest_user_question().startswith("What color")

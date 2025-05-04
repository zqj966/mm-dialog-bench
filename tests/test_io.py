from pathlib import Path

from mm_dialog_bench.io import load_examples


def test_load_examples():
    examples = load_examples(Path("examples/tiny_dialogs.jsonl"))
    assert len(examples) == 2
    assert examples[0].latest_user_question().startswith("What color")

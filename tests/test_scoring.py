from mm_dialog_bench.scoring import normalize, token_f1, best_answer_score


def test_normalize_strips_case_and_punctuation():
    assert normalize("  White mug! ") == "white mug"


def test_token_f1_partial_overlap():
    assert 0 < token_f1("white ceramic mug", "white mug") < 1


def test_best_answer_score_accepts_aliases():
    exact, f1 = best_answer_score(["white", "a white mug"], "A white mug")
    assert exact is True
    assert f1 == 1.0

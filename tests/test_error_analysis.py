import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "eval"))
from error_analysis import classify  # noqa: E402


def test_each_category_once():
    gold = {(0, 2, "A"), (3, 5, "A"), (6, 8, "A"), (9, 12, "A"), (13, 14, "A")}
    pred = {(0, 2, "A"), (3, 5, "B"), (6, 7, "A"), (10, 13, "B"), (20, 21, "A")}
    got = Counter(c for c, _, _ in classify(gold, pred))
    assert got == {"dogru": 1, "tur": 1, "sinir": 1, "sinir+tur": 1, "kacirma": 1, "fazladan": 1}


def test_one_prediction_matches_one_gold():
    got = Counter(c for c, _, _ in classify({(0, 1, "A"), (2, 3, "A")}, {(0, 3, "A")}))
    assert got == {"sinir": 1, "kacirma": 1}

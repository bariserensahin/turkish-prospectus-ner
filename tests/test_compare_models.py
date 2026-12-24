import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "eval"))
from compare_models import compare, group_counts, holm  # noqa: E402


def test_holm_known_values():
    assert np.allclose(holm([0.01, 0.04, 0.03, 0.005]), [0.03, 0.06, 0.06, 0.02])
    assert holm([0.9, 0.8]) == [1.0, 1.0]


def test_group_counts_sums_sentences_of_same_doc():
    c = np.array([[1, 2, 3], [1, 1, 1], [0, 1, 2]], float)
    assert group_counts(c, ["K1", "K2", "K1"]).tolist() == [[1, 3, 5], [1, 1, 1]]


def test_compare_detects_clear_and_no_difference():
    good, bad = np.tile([9, 10, 10], (2, 30, 1)).astype(float), np.tile([2, 10, 10], (2, 30, 1)).astype(float)
    idx = np.random.default_rng(0).integers(0, 30, size=(500, 30))
    r = compare(good, bad, idx)
    assert abs(r["diff"] - 0.7) < 1e-9 and r["lo"] > 0 and r["p"] < 0.01
    assert compare(good, good, idx)["p"] == 1.0

import sys
from pathlib import Path

import numpy as np
from seqeval.metrics import f1_score
from seqeval.scheme import IOB2

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "eval"))

from significance import counts, f1, paired_bootstrap, spans  # noqa: E402

GOLD = [["B-PER", "I-PER", "O", "B-LEG"], ["O", "B-DATE"], ["B-ROLE", "O", "O"]]
PRED = [["B-PER", "I-PER", "O", "O"], ["O", "B-DATE"], ["I-ROLE", "O", "B-PER"]]


def test_spans_strict_ignores_orphan_i():
    assert spans(["I-ROLE", "O"]) == set()
    assert spans(["B-A", "I-A", "I-B"]) == {(0, 2, "A")}


def test_f1_matches_seqeval_strict():
    ours = float(f1(counts(GOLD, PRED).sum(0)))
    ref = f1_score(GOLD, PRED, mode="strict", scheme=IOB2, average="micro")
    assert abs(ours - ref) < 1e-9


def test_identical_systems_have_zero_diff():
    r = paired_bootstrap(GOLD * 10, PRED * 10, PRED * 10, n=200)
    assert r["diff"] == 0 and r["ci95"] == [0.0, 0.0]


def test_clearly_better_system_has_small_p():
    rng = np.random.default_rng(0)
    gold = [["B-PER", "O"] for _ in range(200)]
    good = [g[:] for g in gold]
    bad = [["O", "O"] if rng.random() < 0.5 else ["B-PER", "O"] for _ in range(200)]
    r = paired_bootstrap(gold, good, bad, n=1000)
    assert r["diff"] > 0 and r["p_a_not_better"] < 0.01

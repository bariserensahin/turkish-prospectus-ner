"""agreement.py ve CoNLL ayrıştırma testleri. Çalıştırma: python -m pytest -q tests"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src" / "eval"))
sys.path.insert(0, str(ROOT / "src" / "data"))
import agreement as ag  # noqa: E402
import import_annotations as ia  # noqa: E402


def test_spans_in_different_units_are_counted_separately():
    # Üç birimde aynı konumda ILAC; B ikinci birimde kaçırıyor -> P 1, R 2/3, F1 0,80
    a = {u: ag.bio_spans(["B-ILAC", "O"]) for u in ("u1", "u2", "u3")}
    b = {"u1": ag.bio_spans(["B-ILAC", "O"]), "u2": ag.bio_spans(["O", "O"]), "u3": ag.bio_spans(["B-ILAC", "O"])}
    units = ["u1", "u2", "u3"]
    gold, pred = ag.keyed(a, units), ag.keyed(b, units)
    assert len(gold) == 3 and len(pred) == 2
    assert abs(ag.prf(gold, pred)[0] - 0.8) < 1e-9


def test_hash_token_is_not_a_comment(tmp_path):
    f = tmp_path / "KT0001.conll"
    f.write_text("#Text=yorum satırı\nDoz\tO\n#\tO\n2\tB-DOZ\n\nİkinci\tO\n", encoding="utf-8")
    assert ag.parse_conll(f) == [["O", "O", "B-DOZ"], ["O"]]
    assert ia.parse_conll(f) == [[("Doz", "O"), ("#", "O"), ("2", "B-DOZ")], [("İkinci", "O")]]

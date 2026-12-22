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


def test_classify_disagreements():
    a = {(0, 1, "ILAC"), (2, 4, "YAN_ETKI"), (5, 7, "HASTALIK"), (8, 9, "DOZ"), (10, 12, "FORM")}
    b = {(0, 1, "ILAC"), (2, 4, "HASTALIK"), (5, 6, "HASTALIK"), (10, 11, "YOL"), (13, 14, "DOZ")}
    assert ag.classify(a, b) == [
        ("tur", (2, 4, "YAN_ETKI"), (2, 4, "HASTALIK")),
        ("sinir", (5, 7, "HASTALIK"), (5, 6, "HASTALIK")),
        ("kacirma", (8, 9, "DOZ"), None),
        ("sinir+tur", (10, 12, "FORM"), (10, 11, "YOL")),
        ("kacirma", None, (13, 14, "DOZ")),
    ]


def test_classify_pairs_each_span_once():
    # A'nın tek uzun span'ini B ikiye bölmüş: bir sınır farkı + bir kaçırma
    out = ag.classify({(0, 5, "YAN_ETKI")}, {(0, 3, "YAN_ETKI"), (4, 5, "YAN_ETKI")})
    assert [c for c, _, _ in out] == ["sinir", "kacirma"]


def test_bootstrap_ci():
    same = {f"KT{i:04d}-s1-x": {(0, 1, "ILAC")} for i in range(12)}
    assert ag.bootstrap_ci(same, same, list(same), n=500) == (1.0, 1.0)
    # KT'lerin yarısında B hiç etiketlememiş: F1 = 2*6/(12+6) = 0,667 aralığın içinde
    half = {u: (v if i % 2 else set()) for i, (u, v) in enumerate(same.items())}
    lo, hi = ag.bootstrap_ci(same, half, list(same), n=2000)
    assert lo < 2 / 3 < hi
    assert ag.bootstrap_ci(same, half, list(same), typ="ILAC", n=2000) == (lo, hi)

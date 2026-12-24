"""assignments.csv testleri: herkesin görevi belli, test/havuz karışmıyor, betik aynı sonucu veriyor."""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src" / "data"))
import make_assignments as ma  # noqa: E402

ANN = ROOT / "data" / "annotation"
ROWS = ma.read_csv(ANN / "assignments.csv")
SPLIT = json.loads((ROOT / "data/splits/split_v2.json").read_text(encoding="utf-8"))


def test_counts_and_split():
    assert Counter(r["gorev"] for r in ROWS) == {"alistirma": 10, "olcum": 3, "test": 30, "test_yedek": 22,
                                                "havuz": 37, "havuz_yedek": 63}
    assert {r["kt_id"] for r in ROWS if r["gorev"] in ("test", "test_yedek")} == set(SPLIT["test"])
    assert {r["kt_id"] for r in ROWS if r["gorev"] not in ("test", "test_yedek")} == set(SPLIT["pool"])
    assert all(r["kaynak"] == "elle_yz" for r in ROWS if r["gorev"] == "test")
    assert all(r["kaynak"] == "denetlenmis" for r in ROWS if r["gorev"] in ("alistirma", "olcum"))
    assert all(r["kaynak"] == "model" for r in ROWS if r["gorev"] == "havuz")
    assert not any(r["kaynak"] or r["etiketleyici1"] for r in ROWS if r["gorev"].endswith("_yedek"))


def test_practice_kts_are_unseen():
    practice = {r["kt_id"] for r in ROWS if r["gorev"] == "alistirma"}
    pilot = set((ANN / "pilot_v1.txt").read_text(encoding="utf-8").split())
    assert not practice & (pilot | ma.GUIDELINE_KTS)
    assert not {r["kt_id"] for r in ROWS if r["gorev"] == "olcum"} & (pilot | ma.GUIDELINE_KTS)
    assert practice == set((ANN / "alistirma_v1.txt").read_text(encoding="utf-8").split())
    assert len({r["atc1"] for r in ROWS if r["kt_id"] in practice}) == 10


def test_double_annotation_has_independent_judge():
    double = [r for r in ROWS if r["etiketleyici2"]]
    assert len(double) == 15 and all(r["gorev"] == "test" for r in double)
    first = Counter(r["etiketleyici1"] for r in ROWS if r["gorev"] == "test")
    assert first == {"A": 15, "C": 15} and all(r["etiketleyici2"] == "B" for r in double)
    assert all((r["etiketleyici1"], r["etiketleyici2"], r["hakem"]) == ("A", "B", "koc") for r in double)


def test_script_reproduces_file():
    drugs = {r["kt_id"]: {"ilac": " ".join(r["name"].split()), "atc1": r["atc1"]}
             for r in ma.read_csv(ROOT / "data/selection/selected_kt.csv")}
    pilot = set((ANN / "pilot_v1.txt").read_text(encoding="utf-8").split())
    assert ma.build(ma.read_csv(ANN / "assignments_v1.csv"), drugs, SPLIT, pilot) == ROWS

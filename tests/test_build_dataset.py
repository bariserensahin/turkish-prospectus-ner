"""build_dataset.py testleri: etiketler doğru yerden alınır, depodaki sürüm dosyası atamayla tutarlı."""
from __future__ import annotations

import csv
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src" / "data"))
import build_dataset as bd  # noqa: E402

with (ROOT / "data/annotation/assignments.csv").open(encoding="utf-8", newline="") as f:
    ROWS = list(csv.DictReader(f))
INFO = json.loads((ROOT / "data/splits/data_v1.json").read_text(encoding="utf-8"))


def test_source_of_each_task():
    row = {"kt_id": "KT9999", "etiketleyici1": "C", "etiketleyici2": ""}
    assert bd.source_of(row | {"gorev": "olcum"}) == "C"
    assert bd.source_of(row | {"gorev": "test"}) == "C"
    assert bd.source_of(row | {"gorev": "test", "etiketleyici1": "A", "etiketleyici2": "B"}) == "hakem"
    assert bd.source_of(row | {"gorev": "havuz"}) == "taslak"
    assert bd.source_of(row | {"gorev": "havuz_yedek"}) is None
    assert bd.source_of(row | {"gorev": "havuz", "kt_id": "KT0130"}) is None


def test_collect_takes_final_or_first_versions(tmp_path, monkeypatch):
    exports, first, draft = tmp_path / "e", tmp_path / "f", tmp_path / "d.zip"
    for base, names in ((exports, ("C", "hakem")), (first, ("A", "B", "C"))):
        for n in names:
            (base / n).mkdir(parents=True)
            for k in ("KT9001", "KT9002"):
                (base / n / f"{k}.conll").write_text(f"{base.name}-{n}", encoding="utf-8")
    with zipfile.ZipFile(draft, "w") as z:
        z.writestr("KT9003.conll", "taslak")
    monkeypatch.setattr(bd, "EXPORTS", exports)
    monkeypatch.setattr(bd, "FIRST", first)
    monkeypatch.setattr(bd, "DRAFT", draft)
    rows = [{"kt_id": "KT9001", "gorev": "test", "etiketleyici1": "A", "etiketleyici2": "B"},
            {"kt_id": "KT9002", "gorev": "test", "etiketleyici1": "C", "etiketleyici2": ""},
            {"kt_id": "KT9003", "gorev": "havuz", "etiketleyici1": "A", "etiketleyici2": ""}]

    def got(ver):
        out = tmp_path / f"o{ver}"
        out.mkdir()
        bd.collect(rows, out, ver)
        return {p.stem: p.read_text(encoding="utf-8") for p in out.iterdir()}

    assert got("") == {"KT9001": "e-hakem", "KT9002": "e-C", "KT9003": "taslak"}
    assert got("B") == {"KT9001": "f-B", "KT9002": "f-C"}


def test_manifest_matches_assignments():
    want = {p: sorted(r["kt_id"] for r in ROWS if r["bolum"] == p and bd.source_of(r)) for p in ("test", "pool")}
    for p, kts in want.items():
        d = INFO["dosyalar"][p]
        assert d["kt_listesi"] == kts and d["kt"] == len(kts)
        assert sum(d["tur"].values()) == d["varlik"] == sum(s["varlik"] for s in d["kaynak"].values())
    assert not set(want["test"]) & set(want["pool"])
    assert INFO["disarida"] == bd.EXCLUDED

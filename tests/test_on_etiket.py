"""on_etiket.py testleri: başlanmış KT korunur, farklı metinde hiçbir şey yazılmaz, zip yolu güvenli."""
from __future__ import annotations

import sys
import zipfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "annotate"))
import on_etiket as oe  # noqa: E402
import server as sv  # noqa: E402

UNITS = {k: [(f"{k}-s1", 1, ["TAMOL", "ağrı", "keser"])] for k in ("KT0001", "KT0002", "KT0003")}


def make(folder: Path, units=UNITS) -> sv.Store:
    return sv.Store(folder, units, {}, set())


def test_loads_fresh_and_keeps_started(tmp_path):
    src = make(tmp_path / "src")
    for k in ("KT0001", "KT0002"):
        src.save(k, [[[0, 1, "ILAC"]]], "suruyor", 0, "", 0)
    target = make(tmp_path / "A")
    target.save("KT0001", [[[1, 2, "HASTALIK"]]], "bitti", 60, "", 0)
    assert oe.load(target, src.folder) == (["KT0002"], ["KT0001"], ["KT0003"])
    assert target.load("KT0001")["birimler"][0]["spans"] == [[1, 2, "HASTALIK"]]
    assert target.entry("KT0001")["durum"] == "bitti" and target.entry("KT0002")["durum"] == "suruyor"
    assert target.load("KT0002")["birimler"][0]["spans"] == [[0, 1, "ILAC"]]
    assert oe.load(target, src.folder)[0] == []  # ikinci çalıştırma hiçbir şeyi ezmez


def test_different_text_writes_nothing(tmp_path):
    other = {**UNITS, "KT0002": [("KT0002-s1", 1, ["BAŞKA", "metin"])]}
    src = make(tmp_path / "src", other)
    src.save("KT0001", [[]], "suruyor", 0, "", 0)
    src.save("KT0002", [[]], "suruyor", 0, "", 0)
    target = make(tmp_path / "A")
    with pytest.raises(ValueError):
        oe.load(target, src.folder)
    assert not target.status()


def test_unzip_takes_only_kt_files_flat(tmp_path):
    with zipfile.ZipFile(tmp_path / "a.zip", "w") as z:
        for n in ("A/KT0001.conll", "../../KT0002.conll", "A/_durum.json", "kod.py"):
            z.writestr(n, "x")
    (tmp_path / "out").mkdir()
    oe.unzip(tmp_path / "a.zip", tmp_path / "out")
    assert sorted(p.name for p in (tmp_path / "out").iterdir()) == ["KT0001.conll", "KT0002.conll"]

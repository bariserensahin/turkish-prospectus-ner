"""unpack_inception.py testleri: INCEpTION zip düzeni -> kişi başına klasör -> agreement.py."""
from __future__ import annotations

import sys
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src" / "data"))
sys.path.insert(0, str(ROOT / "src" / "eval"))
import agreement as ag  # noqa: E402
from unpack_inception import unpack  # noqa: E402

MANIFEST = {"KT0001": ["u1", "u2"]}
CORPUS = {"u1": ["Doz", "#", "2"], "u2": ["Bulantı"]}
A = "Doz O\n# O\n2 B-DOZ\n\nBulantı B-YAN_ETKI\n\n"
B = "Doz O\n# O\n2 B-DOZ\n\nBulantı O\n\n"


def make(tmp_path: Path, files: dict[str, str]) -> Path:
    p = tmp_path / "proje.zip"
    with zipfile.ZipFile(p, "w") as z:
        for n, t in files.items():
            z.writestr(n, t)
    return p


def test_users_are_separated_and_readable_by_agreement(tmp_path):
    z = make(tmp_path, {"annotation/KT0001.conll/a.conll": A, "annotation/KT0001.conll/b.conll": B,
                        "annotation/KT0001.conll/INITIAL_CAS.conll": B, "source/KT0001.conll": B,
                        "annotation_ser/KT0001.conll/a.ser": "x", "curation/KT0001.conll/CURATION_USER.conll": A})
    assert unpack(z, tmp_path / "out", MANIFEST, CORPUS) == {
        "a": {"KT0001": 2}, "b": {"KT0001": 1}, "_hakem": {"KT0001": 2}}
    assert ag.parse_conll(tmp_path / "out/a/KT0001.conll") == [["O", "O", "B-DOZ"], ["B-YAN_ETKI"]]


def test_changed_text_and_missing_format_stop(tmp_path):
    with pytest.raises(SystemExit, match="korpusla"):
        unpack(make(tmp_path, {"annotation/KT0001.conll/a.conll": A.replace("Doz", "Dozu")}), tmp_path, MANIFEST, CORPUS)
    with pytest.raises(SystemExit, match="Secondary format"):
        unpack(make(tmp_path, {"annotation_ser/KT0001.conll/a.ser": "x"}), tmp_path, MANIFEST, CORPUS)


def test_agreement_reads_the_same_format_as_import(tmp_path):
    f = tmp_path / "x.conll"
    f.write_text("# yorum\nDoz\tO\n#\tO\n2\tB-DOZ\n", encoding="utf-8")
    assert ag.parse_conll(f) == [["O", "O", "B-DOZ"]]

"""Etiketleri görev ve kişiye göre doğru yerden toplayıp veri setinin sürümünü üretir.

Girdi (git dışı, metin içerir):
  data/annotation/exports/C            alıştırma, ölçüm ve C'nin test KT'leri
  data/annotation/exports/hakem        A–B test KT'lerinin hakemlikten sonraki hali
  data/processed/havuz_on_etiket.zip   havuz: yapay zekâ taslağı (kaynak = model)
  data/processed/etiket_yedek/test_ilk_20261224/{A,B,C}  testin ilk, düzeltilmemiş sürümleri
Çıktı:
  data/annotated/{pool,test}.jsonl     deneylerin okuduğu dosyalar (git dışı)
  data/annotated/test_ilk_{A,B}.jsonl  C'nin ilk sürümü + A'nın ya da B'nin ilk sürümü (git dışı)
  data/splits/data_v1.json             KT listesi, sayılar, SHA-256 (metin yok, depoda)

  python src/data/build_dataset.py            üretir
  python src/data/build_dataset.py --check    üretip depodaki data_v1.json ile karşılaştırır, yazmaz
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import zipfile
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_kshot import entity_types  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
EXPORTS = DATA / "annotation" / "exports"
FIRST = DATA / "processed" / "etiket_yedek" / "test_ilk_20261224"
DRAFT = DATA / "processed" / "havuz_on_etiket.zip"
MANIFEST = DATA / "splits" / "data_v1.json"
EXCLUDED = {"KT0130": "bozuk metin (PDF metin katmanı okunmuyor), taslağı boş"}


def source_of(row: dict) -> str | None:
    """Atama satırı -> etiketlerin alınacağı yer: 'C', 'hakem', 'taslak' ya da None (etiketlenmedi)."""
    if row["kt_id"] in EXCLUDED:
        return None
    if row["gorev"] in ("alistirma", "olcum"):
        return "C"
    if row["gorev"] == "test":
        return "hakem" if row["etiketleyici2"] else row["etiketleyici1"]
    return "taslak" if row["gorev"] == "havuz" else None


def collect(rows: list[dict], dst: Path, first: str = "") -> None:
    """KT dosyalarını dst'ye kopyalar. first='A'/'B' ise yalnız testin ilk sürümleri alınır."""
    with zipfile.ZipFile(DRAFT) as z:
        for r in rows:
            k, src = r["kt_id"], source_of(r)
            if src is None or (first and r["gorev"] != "test"):
                continue
            if src == "taslak":
                (dst / f"{k}.conll").write_bytes(z.read(f"{k}.conll"))
            else:
                base = FIRST / (first if src == "hakem" else src) if first else EXPORTS / src
                shutil.copyfile(base / f"{k}.conll", dst / f"{k}.conll")


def import_to(exports: Path, out: Path) -> None:
    r = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "src/data/import_annotations.py"),
                        "--exports", str(exports), "--out", str(out)], capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        raise SystemExit(r.stderr)
    print(r.stdout.strip().splitlines()[-1])


def stats(path: Path, kaynak: dict[str, str]) -> dict:
    rows = [json.loads(l) for l in path.open(encoding="utf-8")]
    types = Counter(t for r in rows for t in entity_types(r["tags"]))
    kts = sorted({r["id"].split("-")[0] for r in rows})
    out = {"sha256": hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest(), "kt": len(kts),
           "birim": len(rows), "token": sum(len(r["tokens"]) for r in rows),
           "varlik": sum(types.values()), "tur": dict(sorted(types.items()))}
    if kaynak:
        out["kaynak"] = {s: {"kt": sum(kaynak[k] == s for k in kts),
                             "varlik": sum(len(entity_types(r["tags"])) for r in rows if kaynak[r["id"].split("-")[0]] == s)}
                         for s in sorted({kaynak[k] for k in kts})}
        out["kt_listesi"] = kts
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="yazmadan, depodaki data_v1.json ile karşılaştırır")
    a = ap.parse_args()
    with (DATA / "annotation" / "assignments.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    kaynak = {r["kt_id"]: r["kaynak"] for r in rows}
    with tempfile.TemporaryDirectory() as tmp:
        built = {}
        for first in ("", "A", "B"):
            src, out = Path(tmp) / f"src{first}", Path(tmp) / f"out{first}"
            src.mkdir()
            collect(rows, src, first)
            import_to(src, out)
            if first:
                built[f"test_ilk_{first}"] = out / "test.jsonl"
            else:
                built |= {p: out / f"{p}.jsonl" for p in ("test", "pool")}
        info = {"surum": "v1", "disarida": EXCLUDED,
                "dosyalar": {n: stats(p, {} if n.startswith("test_ilk") else kaynak) for n, p in built.items()}}
        if a.check:
            if json.loads(MANIFEST.read_text(encoding="utf-8")) != info:
                raise SystemExit("data_v1.json ile AYNI DEĞİL")
            print("data_v1.json ile aynı")
            return
        (DATA / "annotated").mkdir(exist_ok=True)
        for n, p in built.items():
            shutil.copyfile(p, DATA / "annotated" / f"{n}.jsonl")
    MANIFEST.write_text(json.dumps(info, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    for n, s in info["dosyalar"].items():
        print(n, {k: s[k] for k in ("kt", "birim", "token", "varlik", "tur")}, s.get("kaynak", ""))


if __name__ == "__main__":
    main()

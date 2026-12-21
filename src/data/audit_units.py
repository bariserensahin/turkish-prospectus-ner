"""Birim kalite denetimi: rastgele N birimi yazdırır, hatalar CSV'ye işlenir.

Kullanım:
  python src/data/audit_units.py            # 50 birimi ekrana basar (tohum sabit)
  python src/data/audit_units.py --init     # reports/unit_audit_v1.csv şablonunu yazar

Denetçi birimleri okuyup hataları hata türüyle işaretler:
  bozuk_karakter | yanlis_birlesen | kopan_birim | yanlis_bolum | metin_yok | diger
CSV'de metin tutulmaz (YALNIZ birim kimliği + hata türü) — raporun
"metin depoya girmez" kuralına uyması için. Hedef: hata oranı < %2.
"""
from __future__ import annotations

import argparse
import csv
import json
import random
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parents[2]
CORPUS = ROOT / "data" / "processed" / "corpus.jsonl"
REPORT = ROOT / "reports" / "unit_audit_v1.csv"
HATA_TURLERI = ["bozuk_karakter", "yanlis_birlesen", "kopan_birim", "yanlis_bolum", "metin_yok", "diger"]


def load_units() -> list[dict]:
    return [json.loads(l) for l in CORPUS.open(encoding="utf-8") if l.strip()]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("-n", type=int, default=50)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--init", action="store_true", help="CSV şablonunu oluştur")
    a = ap.parse_args()

    units = load_units()
    rng = random.Random(a.seed)
    sample = rng.sample(units, min(a.n, len(units)))

    if a.init or not REPORT.exists():
        REPORT.parent.mkdir(parents=True, exist_ok=True)
        with REPORT.open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["unit_id", "hata_turu", "not"])
            for u in sample:
                w.writerow([u["id"], "", ""])
        print(f"Şablon -> {REPORT} ({len(sample)} birim)")

    for i, u in enumerate(sample, 1):
        print(f"\n[{i:02d}] {u['id']}  (bölüm {u['section']}, {u['kt_id']})")
        print("  " + u["text"])


if __name__ == "__main__":
    main()

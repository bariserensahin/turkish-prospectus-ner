"""Test / havuz bölmesini KT (= etkin madde) düzeyinde yapar ve dondurur.

Her etkin maddeden yalnız bir KT seçildiği için KT düzeyinde bölme, etkin madde düzeyinde
bölme ile aynıdır: aynı etkin madde hem havuzda hem testte olamaz.
Bölme ATC ana grubuna göre tabakalıdır (her gruptan ~%30 test).

Çıktı (git içi, yalnız kimlikler): data/splits/split_v1.json
Test seti dondurulduktan sonra değiştirilmez; değişiklik gerekiyorsa split_v2 açılır.
"""
from __future__ import annotations

import argparse
import csv
import json
import random
from collections import defaultdict

from common import DATA, SELECTION_DIR, SPLITS


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--test-frac", type=float, default=0.30)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--version", default="v1")
    a = ap.parse_args()

    usable = {r["kt_id"] for r in csv.DictReader((DATA / "interim" / "extract_report.csv").open(encoding="utf-8"))
              if r["status"] == "ok"}
    by_atc = defaultdict(list)
    for r in csv.DictReader((SELECTION_DIR / "selected_kt.csv").open(encoding="utf-8")):
        if r["kt_id"] in usable:
            by_atc[r["atc1"]].append(r["kt_id"])
    rng = random.Random(a.seed)
    test, pool = [], []
    for g in sorted(by_atc):
        ids = sorted(by_atc[g])
        rng.shuffle(ids)
        k = round(len(ids) * a.test_frac)
        test += ids[:k]
        pool += ids[k:]
    out = SPLITS / f"split_{a.version}.json"
    if out.exists():
        raise SystemExit(f"{out} zaten var; dondurulmuş bölme üzerine yazılmaz. Yeni sürüm için --version kullanın.")
    SPLITS.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"version": a.version, "seed": a.seed, "test_frac": a.test_frac,
                               "test": sorted(test), "pool": sorted(pool)}, indent=1), encoding="utf-8")
    print(f"test={len(test)} KT, havuz={len(pool)} KT -> {out}")


if __name__ == "__main__":
    main()

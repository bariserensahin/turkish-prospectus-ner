"""selected_kt.csv'ye ruhsat tarihi (RUHSAT TARİHİ) sütunu ekler.

Eşleme (tam ürün adı eşleşmediği için yaklaşık):
  1. Adaylar: ruhsat listesinde etkin madde anahtarı (fold) ve ATC kodu aynı olan satırlar.
     ADAY bulunamazsa yalnız etkin madde anahtarına düşülür.
  2. Adaylar arasında KT belgesindeki ürün adı (selected_kt.name) ile ruhsat
     ÜRÜN ADI arasındaki ortak token sayısına göre en iyi eşleşme seçilir.
  3. En iyi eşleşmenin ortak token sayısı 2'nin altındaysa tarih boş bırakılır.

Bu bir yaklaşık eşleşmedir; B'nin kirlenme alt seti seçiminde date_kt
(KT onay tarihi, kesin) ile birlikte kullanılması önerilir. DECISIONS.md'ye bak.

Kullanım: python src/data/license_dates.py   (data/catalog/ruhsat.xlsx gerekir)
"""
from __future__ import annotations

import csv

import pandas as pd

from common import CATALOG_DIR, SELECTION_DIR
from select_drugs import fold

MIN_OVERLAP = 2


def name_tokens(s: str) -> set[str]:
    # Güç, miktar ve ambalaj gürültüsünü at
    drop = {"MG", "MCG", "G", "ML", "MGML", "ADET", "TABLET", "FILM", "KAPLI", "I", "V", "VE"}
    return {t for t in fold(s).split() if t not in drop and not any(ch.isdigit() for ch in t)}


def main() -> None:
    r = pd.read_excel(CATALOG_DIR / "ruhsat.xlsx", header=1)
    r = r[r["ATC KODU"].notna()].copy()
    r["ekey"] = r["ETKİN MADDE"].astype(str).map(fold)
    r["atc"] = r["ATC KODU"].astype(str).str.strip()
    r["fkey"] = r["RUHSAT SAHİBİ"].astype(str).map(fold)
    r["nkey"] = r["ÜRÜN ADI"].astype(str).map(lambda s: frozenset(name_tokens(s)))
    r["date"] = pd.to_datetime(r["RUHSAT TARİHİ"], errors="coerce")

    by_ekey: dict[str, list[pd.Series]] = {}
    for _, row in r.iterrows():
        by_ekey.setdefault(row["ekey"], []).append(row)

    path = SELECTION_DIR / "selected_kt.csv"
    rows = list(csv.DictReader(path.open(encoding="utf-8")))
    fields = [f for f in rows[0].keys() if f != "date_ruhsat"] + ["date_ruhsat"]
    hit = empty = 0
    for row in rows:
        want = name_tokens(row["name"])
        cands = [x for x in by_ekey.get(fold(row["element"]), []) if x["atc"] == row["atc"]]
        if not cands:
            cands = by_ekey.get(fold(row["element"]), [])
        best, best_score = None, 0
        for x in cands:
            score = len(want & x["nkey"])
            if score > best_score:
                best, best_score = x, score
        if best is not None and best_score >= MIN_OVERLAP and pd.notna(best["date"]):
            row["date_ruhsat"] = best["date"].strftime("%Y-%m-%d")
            hit += 1
        else:
            row["date_ruhsat"] = ""
            empty += 1
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print(f"ruhsat tarihi bulunan: {hit}, boş: {empty} -> {path}")


if __name__ == "__main__":
    main()

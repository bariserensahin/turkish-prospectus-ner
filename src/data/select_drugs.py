"""Etiketlenecek kullanma talimatlarını (KT) seçer.

Kurallar (DECISIONS.md ile aynı):
  * Yalnız tek etkin maddeli ürünler (kombinasyonlar dışarıda).
  * Her etkin maddeden en çok bir KT: jenerik kopyalar neredeyse aynı metni taşır,
    birden fazlası test setine sızıntı yaratır.
  * ATC kodu, Ruhsatlı Beşeri Tıbbi Ürünler listesinden etkin madde adıyla eşlenir.
  * 14 ATC ana grubundan (A..V) dengeli, sabit tohumla rastgele seçim.
  * Seçilen etkin madde için en güncel KT onay tarihli ürün alınır.

Çıktı (git içi, metin içermez): data/selection/selected_kt.csv
"""
from __future__ import annotations

import argparse
import re
import unicodedata

import pandas as pd

from common import CATALOG_DIR, SELECTION_DIR, norm_name


def fold(s: str) -> str:
    """Eşleştirme anahtarı: büyük harf, Türkçe aksanlar kaldırılmış, yalnız harf-rakam."""
    s = norm_name(s).replace("\u0130", "I").replace("\u0131", "I")
    s = "".join(ch for ch in unicodedata.normalize("NFKD", s) if not unicodedata.combining(ch))
    return " ".join(re.sub(r"[^A-Z0-9 ]", " ", s).split())


def atc_map() -> pd.Series:
    r = pd.read_excel(CATALOG_DIR / "ruhsat.xlsx", header=1)
    r = r[r["ATC KODU"].notna()].copy()
    r["key"] = r["ETK\u0130N MADDE"].map(fold)
    r["atc"] = r["ATC KODU"].astype(str).str.strip()
    return r.groupby("key")["atc"].agg(lambda x: x.value_counts().index[0])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=170, help="aday KT sayısı (bozuk PDF payı dahil)")
    ap.add_argument("--seed", type=int, default=42)
    a = ap.parse_args()

    c = pd.read_csv(CATALOG_DIR / "kt_catalog.csv", dtype=str).fillna("")
    c = c[c.url_kt.str.endswith(".pdf")]
    combo = c.element.str.contains(r",|\+|/| - ", regex=True)
    c = c[~combo].copy()
    c["key"] = c.element.map(fold)
    c["atc"] = c.key.map(atc_map())
    c = c.dropna(subset=["atc"])
    c["atc1"] = c.atc.str[0]
    c["kt_date"] = pd.to_datetime(c.date_kt, format="%d/%m/%Y", errors="coerce")

    # Her etkin madde için en güncel KT'li ürün
    c = c.sort_values("kt_date", ascending=False).drop_duplicates("key")

    groups = sorted(c.atc1.unique())
    quota = {g: a.n // len(groups) for g in groups}
    for g in groups[: a.n - sum(quota.values())]:
        quota[g] += 1
    picked, spare = [], 0
    for g in groups:  # küçük gruplar kotayı dolduramazsa kalan sonra dağıtılır
        pool = c[c.atc1 == g]
        k = min(quota[g], len(pool))
        spare += quota[g] - k
        picked.append(pool.sample(k, random_state=a.seed))
    sel = pd.concat(picked)
    if spare:
        rest = c.drop(sel.index)
        sel = pd.concat([sel, rest.sample(spare, random_state=a.seed)])

    sel = sel.sort_values(["atc", "key"]).reset_index(drop=True)
    sel.insert(0, "kt_id", [f"KT{i:04d}" for i in range(1, len(sel) + 1)])
    cols = ["kt_id", "name", "element", "atc", "atc1", "firm", "date_kt", "url_kt", "url_kub"]
    SELECTION_DIR.mkdir(parents=True, exist_ok=True)
    out = SELECTION_DIR / "selected_kt.csv"
    sel[cols].to_csv(out, index=False, encoding="utf-8")
    print(f"{len(sel)} KT seçildi -> {out}")
    print(sel.atc1.value_counts().sort_index().to_string())


if __name__ == "__main__":
    main()

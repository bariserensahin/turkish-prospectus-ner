"""Seçilen KT PDF'lerini indirir (data/raw/kt/<kt_id>.pdf, git dışı).

İstekler arasında bekleme vardır; zaten inmiş dosyalar atlanır.
"""
from __future__ import annotations

import argparse
import csv
import time

import requests

from common import RAW_KT, SELECTION_DIR, USER_AGENT


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--delay", type=float, default=1.5)
    a = ap.parse_args()
    RAW_KT.mkdir(parents=True, exist_ok=True)
    s = requests.Session()
    s.headers["User-Agent"] = USER_AGENT
    rows = list(csv.DictReader((SELECTION_DIR / "selected_kt.csv").open(encoding="utf-8")))
    ok = fail = skip = 0
    for row in rows:
        out = RAW_KT / f"{row['kt_id']}.pdf"
        if out.exists() and out.stat().st_size > 0:
            skip += 1
            continue
        try:
            r = s.get(row["url_kt"], timeout=120)
            r.raise_for_status()
            if not r.content.startswith(b"%PDF"):
                raise ValueError("PDF değil")
            out.write_bytes(r.content)
            ok += 1
        except Exception as e:  # noqa: BLE001
            fail += 1
            print(f"  HATA {row['kt_id']} {row['name']}: {e}")
        time.sleep(a.delay)
    print(f"indirildi={ok} atlandı={skip} hata={fail} -> {RAW_KT}")


if __name__ == "__main__":
    main()

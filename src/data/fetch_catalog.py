"""TİTCK KÜB/KT listesini ve Ruhsatlı Beşeri Tıbbi Ürünler listesini indirir.

Çıktılar (git dışı):
  data/catalog/kt_catalog.csv   -> ürün adı, etkin madde, firma, onay tarihleri, KÜB ve KT PDF adresleri
  data/catalog/ruhsat.xlsx      -> ATC kodlarını içeren ruhsatlı ürünler listesi

Kaynak sayfalar:
  https://www.titck.gov.tr/kubkt          (KÜB/KT arama tablosu)
  https://www.titck.gov.tr/dinamikmodul/85 (Ruhsatlı Beşeri Tıbbi Ürünler Listesi, haftalık)

Sunucuyu yormamak için istekler arasında bekleme vardır.
"""
from __future__ import annotations

import argparse
import csv
import re
import time

import requests

from common import CATALOG_DIR, USER_AGENT

BASE = "https://www.titck.gov.tr"
COLUMNS = ["name", "element", "firmName", "confirmationDateKub",
           "confirmationDateKt", "documentPathKub", "documentPathKt"]
HREF = re.compile(r'href="([^"]+)"')


def open_session() -> tuple[requests.Session, str]:
    s = requests.Session()
    s.headers["User-Agent"] = USER_AGENT
    r = s.get(f"{BASE}/kubkt", timeout=60)
    r.raise_for_status()
    token = re.search(r'_token:\s*"([^"]+)"', r.text).group(1)
    return s, token


def fetch_page(s: requests.Session, token: str, start: int, length: int, draw: int) -> dict:
    data = {"_token": token, "draw": draw, "start": start, "length": length,
            "search[value]": "", "order[0][column]": 4, "order[0][dir]": "desc"}
    for i, c in enumerate(COLUMNS):
        data[f"columns[{i}][data]"] = c
    r = s.post(f"{BASE}/getkubktviewdatatable", data=data,
               headers={"X-Requested-With": "XMLHttpRequest"}, timeout=120)
    r.raise_for_status()
    return r.json()


def href(cell: str | None) -> str:
    m = HREF.search(cell or "")
    return m.group(1).replace("\\/", "/") if m else ""


def fetch_kt_catalog(page_size: int, delay: float) -> int:
    s, token = open_session()
    out = CATALOG_DIR / "kt_catalog.csv"
    rows, start, draw, total = [], 0, 1, None
    while total is None or start < total:
        js = fetch_page(s, token, start, page_size, draw)
        total = js["recordsFiltered"]
        for d in js["data"]:
            rows.append({
                "name": d["name"], "element": d["element"], "firm": d["firmName"],
                "date_kub": d["confirmationDateKub"], "date_kt": d["confirmationDateKt"],
                "url_kub": href(d["documentPathKub"]), "url_kt": href(d["documentPathKt"]),
            })
        print(f"  {len(rows)}/{total}")
        start += page_size
        draw += 1
        time.sleep(delay)
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"KT listesi: {len(rows)} kayıt -> {out}")
    return len(rows)


def fetch_ruhsat_list() -> None:
    s = requests.Session()
    s.headers["User-Agent"] = USER_AGENT
    page = s.get(f"{BASE}/dinamikmodul/85", timeout=60).text
    links = re.findall(r'href="([^"]*RuhsatlBeeriTbbirnlerListesi[^"]*\.xlsx)"', page)
    if not links:
        raise SystemExit("Ruhsatlı ürünler listesi bağlantısı bulunamadı; sayfa yapısı değişmiş olabilir.")
    url = links[0]  # sayfadaki ilk bağlantı en güncel liste
    out = CATALOG_DIR / "ruhsat.xlsx"
    out.write_bytes(s.get(url, timeout=120).content)
    (CATALOG_DIR / "ruhsat_source.txt").write_text(url + "\n", encoding="utf-8")
    print(f"Ruhsatlı ürünler listesi -> {out}\n  kaynak: {url}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--page-size", type=int, default=500)
    ap.add_argument("--delay", type=float, default=1.5, help="istekler arası bekleme (sn)")
    a = ap.parse_args()
    CATALOG_DIR.mkdir(parents=True, exist_ok=True)
    fetch_kt_catalog(a.page_size, a.delay)
    fetch_ruhsat_list()


if __name__ == "__main__":
    main()

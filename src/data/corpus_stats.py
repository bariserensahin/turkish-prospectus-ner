"""Derlem istatistiklerini reports/corpus_stats.md olarak üretir (tek komut).

Kullanım: python src/data/corpus_stats.py
Girdi : data/processed/corpus.jsonl, data/splits/split_*.json (en yeni),
        data/selection/selected_kt.csv, data/interim/extract_report.csv,
        data/interim/section_report.csv
"""
from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"


def latest(p: Path, pat: str) -> Path:
    return sorted(p.glob(pat))[-1]


def main() -> None:
    rows = [json.loads(l) for l in (DATA / "processed" / "corpus.jsonl").open(encoding="utf-8") if l.strip()]
    split = json.loads(latest(DATA / "splits", "split_*.json").read_text(encoding="utf-8"))
    sel = {r["kt_id"]: r for r in csv.DictReader((DATA / "selection" / "selected_kt.csv").open(encoding="utf-8"))}
    ext = {r["kt_id"]: r for r in csv.DictReader((DATA / "interim" / "extract_report.csv").open(encoding="utf-8"))}
    sec = {r["kt_id"]: r["sections_found"] for r in csv.DictReader((DATA / "interim" / "section_report.csv").open(encoding="utf-8"))}

    kt_part = {k: "test" for k in split["test"]} | {k: "pool" for k in split["pool"]}
    kt_rows = Counter(r["kt_id"] for r in rows)
    toks = sum(len(r["tokens"]) for r in rows)

    L = ["# Derlem istatistikleri", "",
         f"Üretim: `python src/data/corpus_stats.py` · Birim tanımı: cümle ya da madde işaretli öğe.", "",
         "## Genel", "",
         f"- Seçilen KT adayı: {len(sel)}",
         f"- Metin çıkarılabilen KT: {sum(1 for v in ext.values() if v['status'] == 'ok')}",
         f"- Taranmış/bozuk PDF (elendi): {sum(1 for v in ext.values() if v['status'] != 'ok')}",
         f"- Derlemde birimi olan KT: {len(kt_rows)}",
         f"- Toplam birim: {len(rows)} · Toplam token: {toks:,}",
         f"- Ortalama birim uzunluğu: {toks / max(len(rows), 1):.1f} token",
         f"- Bölünme: test {len(split['test'])} KT / havuz {len(split['pool'])} KT (KT düzeyinde, tohum {split['seed']})",
         "",
         "## Bölüm dağılımı (birim sayısı)", "",
         "| Bölüm | Birim | Test | Havuz |", "| --- | --- | --- | --- |"]
    sec_name = {0: "giriş", 1: "nedir/ne için", 2: "dikkat", 3: "nasıl kullanılır", 4: "yan etkiler", 5: "saklama"}
    for s in sorted({r["section"] for r in rows}):
        sub = [r for r in rows if r["section"] == s]
        t = sum(1 for r in sub if kt_part.get(r["kt_id"]) == "test")
        L.append(f"| {s} {sec_name.get(s, '')} | {len(sub)} | {t} | {len(sub) - t} |")

    L += ["", "## ATC dağılımı (birim sayısı)", "",
          "| ATC | KT | Birim | Test KT |", "| --- | --- | --- | --- |"]
    for atc in sorted({r["atc"] for r in rows}):
        sub = [r for r in rows if r["atc"] == atc]
        kts = {r["kt_id"] for r in sub}
        t = sum(1 for k in kts if kt_part.get(k) == "test")
        L.append(f"| {atc} | {len(kts)} | {len(sub)} | {t} |")

    L += ["", "## Test / havuz karşılaştırması", "",
          "| Ölçüt | Test | Havuz |", "| --- | --- | --- |",
          f"| KT sayısı | {len(split['test'])} | {len(split['pool'])} |"]
    test_rows = [r for r in rows if kt_part.get(r["kt_id"]) == "test"]
    pool_rows = [r for r in rows if kt_part.get(r["kt_id"]) == "pool"]
    L += [f"| Birim | {len(test_rows)} ({len(test_rows)/len(rows):.1%}) | {len(pool_rows)} ({len(pool_rows)/len(rows):.1%}) |",
          f"| Token | {sum(len(r['tokens']) for r in test_rows):,} | {sum(len(r['tokens']) for r in pool_rows):,} |",
          f"| Ortalama birim token | {sum(len(r['tokens']) for r in test_rows)/max(len(test_rows),1):.1f} | {sum(len(r['tokens']) for r in pool_rows)/max(len(pool_rows),1):.1f} |",
          "",
          "## Bölüm tespiti eksik KT'ler", "",
          "| KT | Bulunan bölümler | Test/Havuz |", "| --- | --- | --- |"]
    for kid, found in sorted(sec.items()):
        if found != "12345":
            L.append(f"| {kid} | {found or '(yok)'} | {kt_part.get(kid, 'derlem dışı')} |")

    out = ROOT / "reports" / "corpus_stats.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"-> {out}")


if __name__ == "__main__":
    main()

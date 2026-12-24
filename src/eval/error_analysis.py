"""Hataları otomatik gruplar: sınır, tür, sınır+tür, kaçırma, fazladan (metin yazmaz, yalnız sayılar).

Her tahmin en çok bir altın varlıkla eşleşir. Sıra: birebir aynı (doğru) -> aynı aralık, farklı tür (tür) -> örtüşen,
aynı tür (sınır) -> örtüşen, farklı tür (sınır+tür). Eşleşmeyen altın "kaçırma", eşleşmeyen tahmin "fazladan"dır.

  python src/eval/error_analysis.py --data prosp   -> reports/prosp/hatalar.md (koşu başına ortalama, tohumlar üzerinden)
"""
from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

from collect import load_runs
from significance import TEST, load_pred, spans

ROOT = Path(__file__).resolve().parents[2]
CATS = ["dogru", "sinir", "tur", "sinir+tur", "kacirma", "fazladan"]


def classify(gold: set, pred: set) -> list[tuple[str, tuple | None, tuple | None]]:
    """(kategori, altın, tahmin) listesi."""
    out = [("dogru", s, s) for s in sorted(gold & pred)]
    g, p = sorted(gold - pred), sorted(pred - gold)
    rules = [("tur", lambda a, b: a[:2] == b[:2]),
             ("sinir", lambda a, b: a[2] == b[2] and a[0] < b[1] and b[0] < a[1]),
             ("sinir+tur", lambda a, b: a[0] < b[1] and b[0] < a[1])]
    for cat, ok in rules:
        for a in list(g):
            b = next((x for x in p if ok(a, x)), None)
            if b:
                out.append((cat, a, b))
                g.remove(a)
                p.remove(b)
    return out + [("kacirma", a, None) for a in g] + [("fazladan", None, b) for b in p]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--data", choices=TEST, default="prosp")
    a = ap.parse_args()
    gold = {r["id"]: spans(r["tags"]) for r in map(json.loads, TEST[a.data].open(encoding="utf-8"))}
    total, swaps, n = defaultdict(Counter), defaultdict(Counter), Counter()
    for r in load_runs(a.data):
        if r["n_test"] != len(gold):
            continue
        pred, key = load_pred(ROOT / "experiments/runs" / r["run"]), (r["model"], str(r["k"]))
        n[key] += 1
        for i, g in gold.items():
            for cat, x, y in classify(g, spans(pred[i])):
                total[key][cat] += 1
                if cat == "tur":
                    swaps[key][f"{x[2]} → {y[2]}"] += 1
    order = ["0", "1", "5", "10", "20", "insan", "50", "100", "full"]
    lines = [f"# {a.data.upper()}: hata türleri", "",
             f"Koşu başına ortalama sayı (tohumlar üzerinden). Testte {sum(map(len, gold.values()))} varlık var. "
             "Üretim: `src/eval/error_analysis.py`.", "",
             "| Model | K | " + " | ".join(CATS) + " | En sık tür karışması |", "| --- " * (len(CATS) + 3) + "|"]
    for key in sorted(total, key=lambda x: (x[0], order.index(x[1]))):
        top = "; ".join(f"{s} ({c / n[key]:.0f})" for s, c in swaps[key].most_common(2))
        lines.append(f"| {key[0]} | {key[1]} | " + " | ".join(f"{total[key][c] / n[key]:.0f}" for c in CATS) + f" | {top} |")
    f = ROOT / "reports" / a.data / "hatalar.md"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines[4:]))


if __name__ == "__main__":
    main()

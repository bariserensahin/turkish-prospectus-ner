"""Az-veri (K-shot) eğitim alt kümeleri: Yang & Katiyar (2020) açgözlü örnekleme.

Algoritma (tür başına en az K varlık):
  1. Türler havuzdaki varlık sayısına göre artan sıralanır (en seyrek tür önce).
  2. Sıradaki tür için, o türün sayacı K'dan küçük oldukça, o türü içeren ve henüz seçilmemiş rastgele bir
     cümle eklenir. Eklenen cümledeki bütün varlıklar kendi türlerinin sayacını artırır.
  3. Bütün türler >= K olunca durulur. Sık türler K'yı aşabilir; gerçek sayılar dosyaya yazılır.
Sayım varlık (span) düzeyindedir, token düzeyinde değil.

Örnek:
  python src/data/make_kshot.py --data tlner
  -> experiments/splits/tlner_K{1,5,10,20,50,100}_seed{1..5}.json ve tlner_summary.csv
  python src/data/make_kshot.py --data prosp    (K = 1, 5, 10, 20; havuzda YOL 41, SIKLIK_SURE 42 varlık var)
"""
from __future__ import annotations

import argparse
import csv
import json
import random
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
POOLS = {
    "tlner": ROOT / "data/external/tlner/train.jsonl",
    "prosp": ROOT / "data/annotated/pool.jsonl",
}
OUT = ROOT / "experiments/splits"
KS = {"tlner": (1, 5, 10, 20, 50, 100), "prosp": (1, 5, 10, 20)}
SEEDS = (1, 2, 3, 4, 5)


def entity_types(tags: list[str]) -> list[str]:
    """BIO etiket dizisindeki her varlığın türü (sırayla). Başıboş I-X de yeni varlık sayılır."""
    out, prev = [], "O"
    for t in tags:
        if t.startswith("B-") or (t.startswith("I-") and prev[2:] != t[2:]):
            out.append(t[2:])
        prev = t if t != "O" else "O"
    return out


def greedy_kshot(rows: list[dict], k: int, seed: int) -> tuple[list[str], Counter]:
    rng = random.Random(seed)
    ents = {r["id"]: Counter(entity_types(r["tags"])) for r in rows}
    total = Counter()
    for c in ents.values():
        total.update(c)
    chosen, counts = [], Counter()
    for typ in sorted(total, key=lambda t: (total[t], t)):
        candidates = sorted(i for i, c in ents.items() if c[typ] > 0)
        rng.shuffle(candidates)
        for cid in candidates:
            if counts[typ] >= k:
                break
            if cid in chosen:
                continue
            chosen.append(cid)
            counts.update(ents[cid])
    return chosen, counts


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", choices=POOLS, default="tlner")
    ap.add_argument("--ks", type=int, nargs="+", help="varsayılan: veri setine göre KS")
    ap.add_argument("--seeds", type=int, nargs="+", default=list(SEEDS))
    a = ap.parse_args()
    a.ks = a.ks or list(KS[a.data])

    rows = [json.loads(l) for l in POOLS[a.data].open(encoding="utf-8") if l.strip()]
    total = Counter(t for r in rows for t in entity_types(r["tags"]))
    types = sorted(total)
    OUT.mkdir(parents=True, exist_ok=True)
    summary = []
    for k in a.ks:
        for s in a.seeds:
            ids, counts = greedy_kshot(rows, k, s)
            short = [t for t in types if counts[t] < k]
            if short and any(total[t] >= k for t in short):
                raise SystemExit(f"K={k} tohum={s}: {short} türleri K'ya ulaşmadı, havuzda yeterli örnek var")
            (OUT / f"{a.data}_K{k}_seed{s}.json").write_text(json.dumps(
                {"data": a.data, "k": k, "seed": s, "method": "yang_katiyar_2020_greedy",
                 "n_sentences": len(ids), "counts": {t: counts[t] for t in types}, "ids": ids},
                ensure_ascii=False, indent=1), encoding="utf-8")
            summary.append({"k": k, "seed": s, "n_sentences": len(ids), **{t: counts[t] for t in types},
                            "below_k": ";".join(short)})
    with (OUT / f"{a.data}_summary.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(summary[0]))
        w.writeheader()
        w.writerows(summary)
    print(f"{len(summary)} alt küme -> {OUT}  (havuz: {len(rows)} cümle, türler: {dict(total)})")


if __name__ == "__main__":
    main()

"""Bütün koşuların metrics.json dosyalarını tek tabloya toplar ve eksik kombinasyonları listeler.

Örnek:
  python src/eval/collect.py --data tlner
  -> reports/results_tlner.csv (koşu başına bir satır) ve ekrana eksik model x K x tohum listesi

Koşu adı kuralı: <veri>_<model>_<K etiketi>_s<tohum>; K etiketi "full", "K0" ya da "<veri>_K<K>_seed<s>".
"""
from __future__ import annotations

import argparse
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUNS = ROOT / "experiments/runs"
KS = {"tlner": (1, 5, 10, 20, 50, 100), "prosp": (1, 5, 10, 20, "insan")}  # insan: yalnız insan denetimli KT'ler
SEEDS = (1, 2, 3, 4, 5)


def parse_k(m: dict, name: str):
    if "k" in m:
        return m["k"]
    if m.get("subset"):
        g = re.search(r"_K(\d+)_seed(\d+)", Path(m["subset"]).stem)
        return int(g.group(1)) if g else "insan"
    return "full" if name.split("_")[-2] == "full" else None


def load_runs(data: str) -> list[dict]:
    rows = []
    for f in sorted(RUNS.glob(f"{data}_*/metrics.json")):
        m = json.loads(f.read_text(encoding="utf-8"))
        name = f.parent.name
        k = parse_k(m, name)
        model = m.get("model", "?").split("/")[-1]
        family = m.get("family", "encoder")
        if family == "gliner":
            model = f"{model}-{m.get('lang')}"
        row = {"run": name, "family": family, "model": model, "k": k, "seed": m.get("seed"),
               "micro_f1": round(m["micro_f1"], 4), "macro_f1": round(m["macro_f1"], 4),
               "hallucination_rate": m.get("hallucination_rate", ""), "n_test": m.get("n_test")}
        for t, v in sorted(m.get("per_type", {}).items()):
            row[f"f1_{t}"] = round(v["f1-score"], 4)
        rows.append(row)
    return rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="tlner")
    a = ap.parse_args()
    rows = load_runs(a.data)
    if not rows:
        raise SystemExit(f"{RUNS} altında {a.data} koşusu yok")
    out = ROOT / "reports" / f"results_{a.data}.csv"
    out.parent.mkdir(exist_ok=True)
    cols = list(dict.fromkeys(c for r in rows for c in r))
    with out.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} koşu -> {out}")

    # Eksik kombinasyonlar: encoder'lar için K x tohum + tam veri
    for model in sorted({r["model"] for r in rows if r["family"] == "encoder"}):
        have = {(r["k"], r["seed"]) for r in rows if r["model"] == model}
        missing = [(k, s) for k in (*KS[a.data], "full") for s in SEEDS if (k, s) not in have]
        print(f"{model}: {len(have)} koşu, eksik {len(missing)}" + (f" -> {missing[:10]}..." if missing else ""))


if __name__ == "__main__":
    main()

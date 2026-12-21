"""İki koşunun katı span mikro F1 farkı için cümle düzeyinde eşleştirilmiş bootstrap (Dror ve ark., 2018).

Örnek:
  python src/eval/significance.py --data tlner \
      --a experiments/runs/tlner_bert-base-turkish-cased_full_s1 \
      --b experiments/runs/tlner_gliner-multi-v2.1-tr_K0_s0

Her bootstrap örneğinde test cümleleri yerine koyarak yeniden çekilir; iki sistem aynı örnek üzerinde puanlanır.
p, B'nin A'dan iyi olmadığı yöndeki tek yönlü değerdir: p = P(F1_A - F1_B <= 0). Gözlenen fark, %95 güven
aralığı ve p raporlanır. Hız için F1, cümle başına doğru/tahmin/altın span sayılarından toplanır.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
TEST = {"tlner": ROOT / "data/external/tlner/test.jsonl", "prosp": ROOT / "data/annotated/test.jsonl"}


def spans(tags: list[str]) -> set[tuple[int, int, str]]:
    """IOB2 katı span'ler (seqeval strict ile aynı: I- ile başlayan span geçersizdir)."""
    out, i = set(), 0
    while i < len(tags):
        if tags[i].startswith("B-"):
            typ, j = tags[i][2:], i + 1
            while j < len(tags) and tags[j] == f"I-{typ}":
                j += 1
            out.add((i, j, typ))
            i = j
        else:
            i += 1
    return out


def counts(gold: list[list[str]], pred: list[list[str]]) -> np.ndarray:
    """Cümle başına [doğru, tahmin, altın] span sayıları."""
    c = []
    for g, p in zip(gold, pred):
        gs, ps = spans(g), spans(p)
        c.append((len(gs & ps), len(ps), len(gs)))
    return np.array(c, dtype=float)


def f1(c: np.ndarray) -> np.ndarray:
    tp, np_, ng = c[..., 0], c[..., 1], c[..., 2]
    prec = np.divide(tp, np_, out=np.zeros_like(tp), where=np_ > 0)
    rec = np.divide(tp, ng, out=np.zeros_like(tp), where=ng > 0)
    return np.divide(2 * prec * rec, prec + rec, out=np.zeros_like(tp), where=(prec + rec) > 0)


def load_pred(run: Path) -> dict[str, list[str]]:
    return {json.loads(l)["id"]: json.loads(l)["pred"] for l in (run / "predictions.jsonl").open(encoding="utf-8")}


def paired_bootstrap(gold, pred_a, pred_b, n: int = 10000, seed: int = 0) -> dict:
    ca, cb = counts(gold, pred_a), counts(gold, pred_b)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(gold), size=(n, len(gold)))
    fa, fb = f1(ca[idx].sum(1)), f1(cb[idx].sum(1))
    d = fa - fb
    obs = float(f1(ca.sum(0)) - f1(cb.sum(0)))
    return {"f1_a": float(f1(ca.sum(0))), "f1_b": float(f1(cb.sum(0))), "diff": obs,
            "ci95": [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))],
            "p_a_not_better": float((d <= 0).mean()), "n_boot": n, "n_sent": len(gold)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", choices=TEST, default="tlner")
    ap.add_argument("--a", required=True, type=Path)
    ap.add_argument("--b", required=True, type=Path)
    ap.add_argument("--n", type=int, default=10000)
    a = ap.parse_args()
    rows = [json.loads(l) for l in TEST[a.data].open(encoding="utf-8") if l.strip()]
    pa, pb = load_pred(a.a), load_pred(a.b)
    rows = [r for r in rows if r["id"] in pa and r["id"] in pb]
    res = paired_bootstrap([r["tags"] for r in rows], [pa[r["id"]] for r in rows], [pb[r["id"]] for r in rows], a.n)
    print(json.dumps({"a": a.a.name, "b": a.b.name, **res}, indent=1))


if __name__ == "__main__":
    main()

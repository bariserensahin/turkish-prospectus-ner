"""Model çiftleri arasındaki mikro F1 farkı: eşleştirilmiş bootstrap + Holm düzeltmesi.

Bir modelin bir K'daki puanı 5 tohumun ortalamasıdır; her bootstrap örneğinde bütün tohumlar aynı test örnekleriyle
puanlanır ve ortalamaların farkı alınır. Prospektüste birimler aynı KT içinde bağımsız olmadığı için KT'ler çekilir;
TLNER'de belge kimliği yok, cümleler çekilir. p iki yönlüdür. Holm düzeltmesi tablodaki bütün çiftlere birden yapılır.

  python src/eval/compare_models.py --data prosp   -> reports/prosp/anlamlilik.md

Yalnız test örneklerinin belirsizliğini ölçer; tohum (alt küme) belirsizliği özet tablodaki ± std'dedir.
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np

from collect import load_runs
from significance import TEST, counts, f1, load_pred

ROOT = Path(__file__).resolve().parents[2]


def holm(p: list[float]) -> list[float]:
    """Holm (1979) düzeltilmiş p değerleri, girdi sırasıyla."""
    order, out, prev = sorted(range(len(p)), key=p.__getitem__), [0.0] * len(p), 0.0
    for rank, i in enumerate(order):
        prev = out[i] = max(prev, min(1.0, (len(p) - rank) * p[i]))
    return out


def group_counts(c: np.ndarray, groups: list[str]) -> np.ndarray:
    """Cümle sayımlarını (cümle, 3) grup (KT) toplamlarına indirir."""
    names = {g: i for i, g in enumerate(dict.fromkeys(groups))}
    out = np.zeros((len(names), 3))
    np.add.at(out, [names[g] for g in groups], c)
    return out


def compare(a: np.ndarray, b: np.ndarray, idx: np.ndarray) -> dict:
    """a, b: (tohum, grup, 3) sayımlar; idx: (örnek, grup) çekilişler."""
    def boot(x):
        return np.mean([f1(s[idx].sum(1)) for s in x], axis=0)
    d = boot(a) - boot(b)
    n = len(d)
    p = min(1.0, 2 * (1 + min((d <= 0).sum(), (d >= 0).sum())) / (n + 1))
    fa, fb = (float(np.mean([f1(s.sum(0)) for s in x])) for x in (a, b))
    return {"f1_a": fa, "f1_b": fb, "diff": fa - fb, "lo": float(np.percentile(d, 2.5)),
            "hi": float(np.percentile(d, 97.5)), "p": float(p)}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--data", choices=TEST, default="prosp")
    ap.add_argument("--n", type=int, default=10000)
    a = ap.parse_args()
    rows = [json.loads(l) for l in TEST[a.data].open(encoding="utf-8") if l.strip()]
    gold = [r["tags"] for r in rows]
    groups = [r["id"].split("-")[0] if a.data == "prosp" else r["id"] for r in rows]
    res = defaultdict(list)
    for r in load_runs(a.data):
        if r["n_test"] != len(rows):
            continue  # testin bir kısmında koşturulan LLM denemeleri
        pred = load_pred(ROOT / "experiments/runs" / r["run"])
        res[(r["model"], str(r["k"]))].append(group_counts(counts(gold, [pred[x["id"]] for x in rows]), groups))
    zero = [m for m, k in res if k == "0"]
    n_g = len(set(groups))
    idx = np.random.default_rng(0).integers(0, n_g, size=(a.n, n_g))
    pairs = []
    for k in ("0", "1", "5", "10", "20", "50", "100", "full"):
        ms = sorted(m for m, kk in res if kk == k)
        pairs += [((x, k), (y, k)) for x, y in combinations(ms, 2)]
        if k != "0":
            pairs += [((x, k), (z, "0")) for x in ms for z in zero]
        if k == "full":  # tam veriyle koşturulamayan modeller (LLM) en büyük K'larıyla karşılaştırılır
            part = sorted(m for m, kk in res if kk == "20" and (m, "full") not in res)
            pairs += [((x, k), (z, "20")) for x in ms for z in part]
    out = [compare(np.array(res[x]), np.array(res[y]), idx) for x, y in pairs]
    lines = [f"# {a.data.upper()}: model farkları", "",
             f"Eşleştirilmiş bootstrap, {a.n} örnek, {n_g} {'KT' if a.data == 'prosp' else 'cümle'}; tohum ortalaması. "
             f"p: iki yönlü, Holm düzeltmeli ({len(pairs)} karşılaştırma). Üretim: `src/eval/compare_models.py`.", "",
             "| A | K | B | K | F1 A | F1 B | Fark | %95 GA | p (Holm) |", "| --- " * 9 + "|"]
    for ((ma, ka), (mb, kb)), r, p in zip(pairs, out, holm([r["p"] for r in out])):
        lines.append(f"| {ma} | {ka} | {mb} | {kb} | {r['f1_a']:.3f} | {r['f1_b']:.3f} | {r['diff']:+.3f} | "
                     f"{r['lo']:+.3f} – {r['hi']:+.3f} | {'<0,001' if p < 0.001 else f'{p:.3f}'} |")
    f = ROOT / "reports" / a.data / "anlamlilik.md"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines[4:]))


if __name__ == "__main__":
    main()

"""Prospektüs sonuçlarını testin üç etiket sürümüyle puanlar: son hali ve kişilerin ilk etiketleri.

Testte son kararları yapay zekâ verdi, havuzun çoğunu da o etiketledi. Modelin yapay zekânın alışkanlıklarını
öğrenip bu yüzden yüksek görünmesi mümkündür; ilk etiketlerle puan ne kadar düşüyor, bu tablo onu gösterir.

  python src/eval/first_labels.py   -> reports/prosp/ilk_etiketler.md

Sütunlar: son = data/annotated/test.jsonl; ilk A / ilk B = C'nin 15 KT'sinin ilk hali + ortak 15 KT'de A'nın ya da
B'nin ilk hali. Ortak satır "Kişiler": ortak 15 KT'de A ile B'nin birbirine göre F1'i (insan tavanı için ölçü).
"""
from __future__ import annotations

import csv
import json
from collections import defaultdict
from pathlib import Path
from statistics import mean, stdev

from collect import load_runs
from significance import counts, f1, load_pred

ROOT = Path(__file__).resolve().parents[2]
ANN = ROOT / "data/annotated"
FILES = {"son": "test", "ilk A": "test_ilk_A", "ilk B": "test_ilk_B"}
K_POS = {str(k): i for i, k in enumerate([0, 1, 5, 10, 20, "insan", "full"])}


def read(name: str) -> dict[str, list[str]]:
    return {r["id"]: r["tags"] for r in map(json.loads, (ANN / f"{name}.jsonl").open(encoding="utf-8"))}


def micro(gold: dict, pred: dict, ids: list[str]) -> float:
    return float(f1(counts([gold[i] for i in ids], [pred[i] for i in ids]).sum(0)))


def main() -> None:
    gold = {v: read(f) for v, f in FILES.items()}
    ids = sorted(gold["son"])
    with (ROOT / "data/annotation/assignments.csv").open(encoding="utf-8", newline="") as f:
        double = {r["kt_id"] for r in csv.DictReader(f) if r["etiketleyici2"]}
    both = [i for i in ids if i.split("-")[0] in double]
    res = defaultdict(lambda: defaultdict(list))
    for r in load_runs("prosp"):
        if r["n_test"] != len(ids):
            continue
        pred = load_pred(ROOT / "experiments/runs" / r["run"])
        for v in FILES:
            res[(r["model"], str(r["k"]))][v].append(micro(gold[v], pred, ids))
    lines = ["# Sonuçlar testin hangi etiketine bağlı?", "",
             "Katı span mikro F1, tohum ortalaması ± std. `son`: yapay zekâ düzeltmesi ve hakemliğinden sonraki etiketler; "
             "`ilk A`, `ilk B`: kişilerin düzeltilmemiş etiketleri (`src/eval/first_labels.py`). `insan`: yalnız insan "
             "denetimli 13 havuz KT'siyle eğitim.", "",
             "| Model | K | n | " + " | ".join(FILES) + " |", "| --- | --- | --- |" + " --- |" * len(FILES)]
    for (m, k), v in sorted(res.items(), key=lambda x: (x[0][0], K_POS[x[0][1]])):
        cells = [f"{mean(x):.3f}" + (f" ± {stdev(x):.3f}" if len(x) > 1 else "") for x in (v[n] for n in FILES)]
        lines.append(f"| {m} | {k} | {len(v['son'])} | " + " | ".join(cells) + " |")
    lines += ["", f"Ortak 15 KT'de ({len(both)} birim) A ile B'nin ilk etiketleri arasında F1: "
              f"{micro(gold['ilk A'], gold['ilk B'], both):.3f}."]
    out = ROOT / "reports/prosp/ilk_etiketler.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines[4:]))


if __name__ == "__main__":
    main()

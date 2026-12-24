"""Encoder protokol matrisi: model x K x tohum. Biten koşular (metrics.json var) atlanır; yarıda kalan
matris aynı komutla kaldığı yerden sürer.

Örnek:
  python src/models/run_matrix.py --data tlner --model dbmdz/bert-base-turkish-cased
  python src/models/run_matrix.py --data tlner --model dbmdz/bert-base-turkish-cased --ks 10 --seeds 1 2 --dry-run

K koşuları experiments/splits/<veri>_K<K>_seed<s>.json alt kümesini kullanır (eğitim tohumu = alt küme tohumu).
"full" bütün eğitim verisidir; 5 tohumla tekrarlanır. "insan" (yalnız prosp) havuzun insan denetimli 13 KT'sidir:
yapay zekâ taslaklarının sonuca etkisini görmek için kontrol koşusu. Hiperparametreler train_encoder.py varsayılanlarıdır
(DECISIONS.md); buradan değiştirilmez.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src" / "data"))
from make_kshot import KS  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", choices=KS, default="tlner")
    ap.add_argument("--model", default="dbmdz/bert-base-turkish-cased")
    ap.add_argument("--ks", nargs="+", help="varsayılan: make_kshot.py'deki K'lar ve full")
    ap.add_argument("--seeds", type=int, nargs="+", default=[1, 2, 3, 4, 5])
    ap.add_argument("--batch", default="8")
    ap.add_argument("--grad-accum", default="2")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    a.ks = a.ks or [*map(str, KS[a.data]), "full"]

    short = a.model.split("/")[-1]
    todo = []
    for k in a.ks:
        for s in a.seeds:
            if k == "full":
                name, extra = f"{a.data}_{short}_full_s{s}", []
            else:
                stem = f"{a.data}_insan" if k == "insan" else f"{a.data}_K{k}_seed{s}"
                subset = ROOT / "experiments/splits" / f"{stem}.json"
                name, extra = f"{a.data}_{short}_{subset.stem}_s{s}", ["--subset", str(subset)]
            if (ROOT / "experiments/runs" / name / "metrics.json").exists():
                continue
            todo.append((name, ["--data", a.data, "--model", a.model, "--seed", str(s), "--batch", a.batch,
                                "--grad-accum", a.grad_accum, "--out", name, *extra]))
    print(f"{len(todo)} koşu yapılacak")
    for i, (name, args) in enumerate(todo, 1):
        print(f"[{i}/{len(todo)}] {name}", flush=True)
        if a.dry_run:
            continue
        t0 = time.time()
        r = subprocess.run([sys.executable, str(ROOT / "src/models/train_encoder.py"), *args],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        last = [l for l in r.stdout.splitlines() if "mikro F1" in l]
        print(f"    {last[-1] if last else 'HATA: ' + r.stderr[-500:]}  ({time.time() - t0:.0f} sn)", flush=True)


if __name__ == "__main__":
    main()

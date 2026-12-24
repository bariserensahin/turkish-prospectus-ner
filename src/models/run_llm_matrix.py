"""LLM'i bütün K × tohum kombinasyonlarında sırayla çalıştırır.

Sıra tohum tohumdur (tohum 1'in bütün K'ları, sonra tohum 2...): yarıda kalırsa elde tam bir eğri olur. Biten koşu
atlanır; yarım koşu run_llm.py'nin önbelleği sayesinde kaldığı cümleden sürer. Aynı komut yeniden çalıştırılabilir.

  python src/models/run_llm_matrix.py --data prosp --model <ollama adı> [--dry-run]
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def jobs(ks: list[int], seeds: list[int]) -> list[tuple[int, int]]:
    return [(k, s) for s in seeds for k in ks]


def done(run: Path, num_ctx: int) -> bool:
    m = run / "metrics.json"
    return m.exists() and json.loads(m.read_text(encoding="utf-8")).get("num_ctx") == num_ctx


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="prosp")
    ap.add_argument("--model", required=True)
    ap.add_argument("--ks", type=int, nargs="+", default=[1, 5, 10, 20])
    ap.add_argument("--seeds", type=int, nargs="+", default=[1, 2, 3, 4, 5])
    ap.add_argument("--num-ctx", type=int, default=8192)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    todo, failed = jobs(a.ks, a.seeds), []
    for i, (k, s) in enumerate(todo, 1):
        name = f"{a.data}_llm-{a.model.replace(':', '-').replace('/', '-')}_K{k}_s{s}"
        skip = done(ROOT / "experiments/runs" / name, a.num_ctx)
        print(f"[{i}/{len(todo)}] {name}{' (var, atlandı)' if skip else ''}", flush=True)
        if skip or a.dry_run:
            continue
        r = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "src/models/run_llm.py"), "--data", a.data,
                            "--model", a.model, "--k", str(k), "--seed", str(s), "--num-ctx", str(a.num_ctx)])
        if r.returncode:
            failed.append(name)
            print(f"HATA: {name}", flush=True)
    print(f"bitti, hatalı koşu: {len(failed)}", flush=True)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()

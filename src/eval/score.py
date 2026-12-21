"""Bütün model aileleri için ortak puanlama ve çıktı biçimi (train_encoder.py ile aynı metrics.json)."""
from __future__ import annotations

import json
from pathlib import Path

from seqeval.metrics import classification_report, f1_score
from seqeval.scheme import IOB2

ROOT = Path(__file__).resolve().parents[2]


def score(y_true: list[list[str]], y_pred: list[list[str]]) -> dict:
    report = classification_report(y_true, y_pred, mode="strict", scheme=IOB2, output_dict=True, zero_division=0)
    return {
        "micro_f1": f1_score(y_true, y_pred, mode="strict", scheme=IOB2, average="micro", zero_division=0),
        "macro_f1": f1_score(y_true, y_pred, mode="strict", scheme=IOB2, average="macro", zero_division=0),
        "per_type": {k: v for k, v in report.items() if not k.endswith("avg")},
    }


def write_run(name: str, rows: list[dict], y_pred: list[list[str]], extra: dict) -> Path:
    """experiments/runs/<name>/{metrics.json, predictions.jsonl} yazar."""
    metrics = {**score([r["tags"] for r in rows], y_pred), "n_test": len(rows), **extra}
    out = ROOT / "experiments/runs" / name
    out.mkdir(parents=True, exist_ok=True)
    (out / "metrics.json").write_text(json.dumps(metrics, indent=1, default=float, ensure_ascii=False),
                                      encoding="utf-8")
    with (out / "predictions.jsonl").open("w", encoding="utf-8") as f:
        for r, p in zip(rows, y_pred):
            f.write(json.dumps({"id": r["id"], "pred": p}, ensure_ascii=False) + "\n")
    print(f"{name}: mikro F1={metrics['micro_f1']:.4f} makro F1={metrics['macro_f1']:.4f} -> {out}")
    return out

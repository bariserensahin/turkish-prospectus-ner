"""GLiNER zero-shot (K = 0) NER.

Örnek:
  python src/models/run_gliner.py --data tlner --lang tr
  python src/models/run_gliner.py --data tlner --lang en

Etiket adları configs/labels_<veri>.json içinden gelir (Türkçe ya da İngilizce). Eşik deneyden önce 0,5'e
sabitlendi. Metin, tokenların tek boşlukla birleşimidir; GLiNER'in karakter aralıkları token sınırına
genişletilerek BIO'ya çevrilir (src/eval/spans.py). GLiNER varsayılan olarak 384 kelimeden uzun girdiyi keser;
kesilen kelime sayısı metrics.json'a yazılır.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import torch
from gliner import GLiNER

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src" / "eval"))
from score import write_run  # noqa: E402
from spans import char_spans_to_bio, join_tokens  # noqa: E402

TEST = {"tlner": ROOT / "data/external/tlner/test.jsonl", "prosp": ROOT / "data/annotated/test.jsonl"}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", choices=TEST, default="tlner")
    ap.add_argument("--model", default="urchade/gliner_multi-v2.1")
    ap.add_argument("--lang", choices=["tr", "en"], default="tr")
    ap.add_argument("--threshold", type=float, default=0.5)
    ap.add_argument("--limit-test", type=int)
    ap.add_argument("--out")
    a = ap.parse_args()

    cfg = json.loads((ROOT / f"configs/labels_{a.data}.json").read_text(encoding="utf-8"))["types"]
    name2type = {v[a.lang]: t for t, v in cfg.items()}
    rows = [json.loads(l) for l in TEST[a.data].open(encoding="utf-8") if l.strip()]
    if a.limit_test:
        rows = rows[: a.limit_test]

    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = GLiNER.from_pretrained(a.model).to(device)
    max_words = getattr(model.config, "max_len", 384)
    y_pred, align = [], {"exact": 0, "expanded": 0}
    truncated = 0
    t0 = time.time()
    for r in rows:
        text, _ = join_tokens(r["tokens"])
        truncated += max(0, len(text.split()) - max_words)
        ents = model.predict_entities(text, list(name2type), threshold=a.threshold, flat_ner=True)
        spans = [{"start": e["start"], "end": e["end"], "label": name2type[e["label"]], "score": e["score"]}
                 for e in ents]
        tags, st = char_spans_to_bio(r["tokens"], spans)
        align = {k: align[k] + st[k] for k in align}
        y_pred.append(tags)
    name = a.out or f"{a.data}_gliner-multi-v2.1-{a.lang}_K0_s0"
    write_run(name, rows, y_pred, {
        "family": "gliner", "model": a.model, "k": 0, "seed": 0, "lang": a.lang, "threshold": a.threshold,
        "labels": name2type, "alignment": align, "truncated_words_approx": truncated,
        "seconds": round(time.time() - t0, 1), "device": device, "data": a.data,
    })


if __name__ == "__main__":
    main()

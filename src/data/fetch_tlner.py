"""TLNER (Türkçe hukuk NER) veri setini Hugging Face'ten indirir ve JSONL olarak kaydeder.

Kaynak: https://huggingface.co/datasets/incidelen/TLNER  (lisans: CC BY-NC 4.0)
Lisans gereği yalnız akademik deneyde kullanılır, bu depoda yeniden dağıtılmaz (data/external git dışıdır).

Çıktı: data/external/tlner/{train,validation,test}.jsonl  -> {"id", "tokens", "tags"} (etiketler metin olarak)
"""
from __future__ import annotations

import json
from collections import Counter

from datasets import load_dataset

from common import EXTERNAL


def main() -> None:
    ds = load_dataset("incidelen/TLNER")
    out_dir = EXTERNAL / "tlner"
    out_dir.mkdir(parents=True, exist_ok=True)
    first = ds[list(ds.keys())[0]]
    print("Sütunlar:", first.column_names)
    print("Özellikler:", first.features)
    tag_col = next(c for c in first.column_names if "tag" in c.lower() or "label" in c.lower())
    feat = first.features[tag_col]
    names = getattr(getattr(feat, "feature", None), "names", None)
    for split, d in ds.items():
        cnt = Counter()
        with (out_dir / f"{split}.jsonl").open("w", encoding="utf-8") as f:
            for i, ex in enumerate(d):
                tags = [names[t] if names and isinstance(t, int) else t for t in ex[tag_col]]
                cnt.update(t[2:] for t in tags if t != "O")
                f.write(json.dumps({"id": f"{split}-{i}", "tokens": ex["tokens"], "tags": tags},
                                   ensure_ascii=False) + "\n")
        print(f"{split}: {len(d)} cümle; varlık token sayıları: {dict(cnt)}")


if __name__ == "__main__":
    main()

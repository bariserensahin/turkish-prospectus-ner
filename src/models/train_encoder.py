"""Encoder (BERTurk, BioBERTurk, XLM-R) ile token sınıflandırma: eğitim + katı span F1.

Örnek (TLNER, tam eğitim):
  python src/models/train_encoder.py --data tlner --model dbmdz/bert-base-turkish-cased --seed 1
Örnek (az veri, Aşama 5'in alt küme dosyası ile):
  python src/models/train_encoder.py --data tlner --subset experiments/splits/tlner_K10_seed1.json

Veri biçimi: JSONL, her satır {"id", "tokens", "tags"} (tags metin: "B-LEG", "O", ...).
Hiperparametreler deneyden önce sabitlenir (DECISIONS.md); test setine bakarak değiştirilmez.
Sonuçlar experiments/runs/<ad>/metrics.json ve predictions.jsonl dosyalarına yazılır.
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np
import torch
from datasets import Dataset
from seqeval.metrics import classification_report, f1_score
from seqeval.scheme import IOB2
from transformers import (AutoModelForTokenClassification, AutoTokenizer, DataCollatorForTokenClassification,
                          Trainer, TrainingArguments, set_seed)

ROOT = Path(__file__).resolve().parents[2]
DATASETS = {
    "tlner": {"train": ROOT / "data/external/tlner/train.jsonl", "test": ROOT / "data/external/tlner/test.jsonl"},
    # Etiketleme bitince: data/annotated/{pool,test}.jsonl (Aşama 4 çıktısı)
    "prosp": {"train": ROOT / "data/annotated/pool.jsonl", "test": ROOT / "data/annotated/test.jsonl"},
}


def read_jsonl(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.open(encoding="utf-8") if l.strip()]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", choices=DATASETS, default="tlner")
    ap.add_argument("--model", default="dbmdz/bert-base-turkish-cased")
    ap.add_argument("--subset", help="eğitimde kullanılacak örnek kimliklerini içeren JSON ({'ids': [...]})")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--epochs", type=float, default=10)
    ap.add_argument("--min-steps", type=int, default=200, help="küçük K'da en az bu kadar adım eğit")
    ap.add_argument("--lr", type=float, default=5e-5)
    ap.add_argument("--batch", type=int, default=16, help="etkin batch = batch x grad-accum")
    ap.add_argument("--grad-accum", type=int, default=1, help="6 GB GPU'da --batch 8 --grad-accum 2 = etkin 16")
    ap.add_argument("--eval-batch", type=int, default=32)
    ap.add_argument("--no-fp16", action="store_true", help="CUDA varken de fp32 kullan")
    ap.add_argument("--max-len", type=int, default=512)
    ap.add_argument("--limit-test", type=int, help="yalnız hızlı deneme için: test setini kısalt")
    ap.add_argument("--out", help="çıktı klasörü adı")
    a = ap.parse_args()
    set_seed(a.seed)

    train = read_jsonl(DATASETS[a.data]["train"])
    test = read_jsonl(DATASETS[a.data]["test"])
    if a.subset:
        keep = set(json.loads(Path(a.subset).read_text(encoding="utf-8"))["ids"])
        train = [r for r in train if r["id"] in keep]
    if a.limit_test:
        test = test[: a.limit_test]
    # Etiket kümesi tüm veriden alınır ki K küçükken görülmeyen tür de modelde bulunsun
    labels = sorted({t for r in read_jsonl(DATASETS[a.data]["train"]) + test for t in r["tags"]})
    l2i = {l: i for i, l in enumerate(labels)}

    tok = AutoTokenizer.from_pretrained(a.model)

    def truncation_stats(rows):
        """max_len yüzünden modele hiç girmeyen kelimeleri sayar (bunlar tahminde 'O' olur)."""
        n_sent, n_words, n_lost = 0, 0, 0
        for i in range(0, len(rows), 256):
            chunk = rows[i:i + 256]
            enc = tok([r["tokens"] for r in chunk], is_split_into_words=True, truncation=True, max_length=a.max_len)
            for j, r in enumerate(chunk):
                seen = max((w for w in enc.word_ids(j) if w is not None), default=-1) + 1
                lost = len(r["tokens"]) - seen
                n_words += len(r["tokens"])
                n_lost += lost
                n_sent += lost > 0
        return {"truncated_sentences": n_sent, "truncated_words": n_lost,
                "truncated_word_ratio": n_lost / max(1, n_words)}

    def encode(batch):
        enc = tok(batch["tokens"], is_split_into_words=True, truncation=True, max_length=a.max_len)
        all_labels = []
        for i, tags in enumerate(batch["tags"]):
            prev, lab = None, []
            for w in enc.word_ids(i):
                # Yalnız kelimenin ilk alt-parçası etiketlenir; diğerleri kayba girmez (-100)
                lab.append(-100 if w is None or w == prev else l2i[tags[w]])
                prev = w
            all_labels.append(lab)
        enc["labels"] = all_labels
        return enc

    cols = ["tokens", "tags"]
    ds_tr = Dataset.from_list([{c: r[c] for c in cols} for r in train]).map(encode, batched=True, remove_columns=cols)
    ds_te = Dataset.from_list([{c: r[c] for c in cols} for r in test]).map(encode, batched=True, remove_columns=cols)

    model = AutoModelForTokenClassification.from_pretrained(
        a.model, num_labels=len(labels), id2label=dict(enumerate(labels)), label2id=l2i)
    steps_per_epoch = max(1, int(np.ceil(len(ds_tr) / (a.batch * a.grad_accum))))
    max_steps = max(a.min_steps, int(a.epochs * steps_per_epoch))
    name = a.out or f"{a.data}_{a.model.split('/')[-1]}_{Path(a.subset).stem if a.subset else 'full'}_s{a.seed}"
    out_dir = ROOT / "experiments/runs" / name
    args = TrainingArguments(output_dir=str(out_dir), per_device_train_batch_size=a.batch,
                             gradient_accumulation_steps=a.grad_accum, per_device_eval_batch_size=a.eval_batch,
                             fp16=torch.cuda.is_available() and not a.no_fp16, learning_rate=a.lr, max_steps=max_steps,
                             warmup_steps=int(0.1 * max_steps), weight_decay=0.01, save_strategy="no", logging_steps=50,
                             seed=a.seed, report_to=[])
    trainer = Trainer(model=model, args=args, train_dataset=ds_tr,
                      data_collator=DataCollatorForTokenClassification(tok))
    t0 = time.time()
    trainer.train()
    train_sec = time.time() - t0

    logits = trainer.predict(ds_te).predictions
    pred_ids = logits.argmax(-1)
    y_true, y_pred = [], []
    for r, p, lab in zip(test, pred_ids, ds_te["labels"]):
        seq = [labels[pi] for pi, li in zip(p, lab) if li != -100]
        gold = r["tags"][: len(seq)]  # max_len ile kesilen uzun cümlelerde kalan kısım tahminsiz kalır
        seq += ["O"] * (len(r["tags"]) - len(seq))
        y_true.append(r["tags"])
        y_pred.append(seq)
        assert len(gold) <= len(seq)
    metrics = {
        "micro_f1": f1_score(y_true, y_pred, mode="strict", scheme=IOB2, average="micro"),
        "macro_f1": f1_score(y_true, y_pred, mode="strict", scheme=IOB2, average="macro"),
        "n_train": len(train), "n_test": len(test), "max_steps": max_steps, "train_seconds": round(train_sec, 1),
        "device": torch.cuda.get_device_name(0) if torch.cuda.is_available() else "cpu",
        "test_truncation": truncation_stats(test), **vars(a),
    }
    report = classification_report(y_true, y_pred, mode="strict", scheme=IOB2, output_dict=True)
    metrics["per_type"] = {k: v for k, v in report.items() if not k.endswith("avg")}
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "metrics.json").write_text(json.dumps(metrics, indent=1, default=float), encoding="utf-8")
    with (out_dir / "predictions.jsonl").open("w", encoding="utf-8") as f:
        for r, p in zip(test, y_pred):
            f.write(json.dumps({"id": r["id"], "pred": p}, ensure_ascii=False) + "\n")
    print(f"mikro F1={metrics['micro_f1']:.4f} makro F1={metrics['macro_f1']:.4f} -> {out_dir}")


if __name__ == "__main__":
    main()

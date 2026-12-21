"""Etiket tutarlılığı taraması: aynı yüzey biçiminin farklı etiket alıp almadığını listeler.

Girdi : data/annotated/{pool,test}.jsonl (import_annotations.py çıktısı;
        her satır {"id", "tokens", "tags"}).
Bulunanlar:
  - ayni_tur_farkli_yer   : aynı ifade her yerde aynı türle etiketli (temiz)
  - farkli_tur            : aynı ifade bir yerde HASTALIK, başka yerde YAN_ETKI gibi
  - eksik_etiket          : ifade bir yerde etiketli, başka yerde tamamen O
Çıktı : --out klasörüne tutarsizlik.csv (varsayılan data/annotation/consistency/,
git dışı — yüzey metni içerir). Sütunlar: surface, turler, n_etiketli, n_etiketsiz,
ornek_birimler.
"""
from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_FILES = [ROOT / "data/annotated/pool.jsonl", ROOT / "data/annotated/test.jsonl"]
DEFAULT_OUT = ROOT / "data/annotation/consistency"

_TR_LOWER = str.maketrans({"İ": "i", "I": "ı"})


def tr_lower(s: str) -> str:
    return s.translate(_TR_LOWER).lower()


def bio_spans(tags: list[str]) -> list[tuple[int, int, str]]:
    spans, start, cur = [], None, None
    for i, t in enumerate(tags + ["O"]):
        if t.startswith("B-") or (t.startswith("I-") and t[2:] != cur):
            if cur is not None:
                spans.append((start, i, cur))
            start, cur = i, t[2:]
        elif t == "O":
            if cur is not None:
                spans.append((start, i, cur))
                start, cur = None, None
    return spans


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--files", type=Path, nargs="+", default=None,
                    help="varsayılan: data/annotated/{pool,test}.jsonl")
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    a = ap.parse_args()

    files = [f for f in (a.files or DEFAULT_FILES) if f.exists()]
    if not files:
        raise SystemExit("annotated jsonl bulunamadı; önce import_annotations.py çalıştırın")

    # surface -> {"types": set, "tagged": [uid...], "untagged": [uid...]}
    vocab = defaultdict(lambda: {"types": set(), "tagged": [], "untagged": []})
    lengths = set()
    rows_in = []
    for fp in files:
        for line in fp.open(encoding="utf-8"):
            if line.strip():
                rows_in.append(json.loads(line))

    for r in rows_in:
        toks, tags = r["tokens"], r["tags"]
        for s, e, t in bio_spans(tags):
            surf = " ".join(tr_lower(x) for x in toks[s:e])
            v = vocab[surf]
            v["types"].add(t)
            v["tagged"].append(r["id"])
            lengths.add(e - s)

    # Etiketsiz geçenleri bul: bilinen yüzeylerin O bölgelerdeki tekrarları
    for r in rows_in:
        toks, tags = r["tokens"], r["tags"]
        n = len(toks)
        for L in lengths:
            for i in range(n - L + 1):
                if any(t != "O" for t in tags[i:i + L]):  # etiketli bölgeye dokunma
                    continue
                surf = " ".join(tr_lower(x) for x in toks[i:i + L])
                if surf in vocab:
                    vocab[surf]["untagged"].append(r["id"])

    a.out.mkdir(parents=True, exist_ok=True)
    n_flag = 0
    with (a.out / "tutarsizlik.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["surface", "turler", "n_etiketli", "n_etiketsiz", "durum", "ornek_birimler"])
        for surf in sorted(vocab):
            v = vocab[surf]
            durumlar = []
            if len(v["types"]) > 1:
                durumlar.append("farkli_tur")
            if v["untagged"]:
                durumlar.append("eksik_etiket")
            if not durumlar:
                continue
            n_flag += 1
            ornek = sorted(set(v["tagged"] + v["untagged"]))[:5]
            w.writerow([surf, ";".join(sorted(v["types"])), len(v["tagged"]),
                        len(v["untagged"]), "+".join(durumlar), ";".join(ornek)])
    print(f"{len(rows_in)} birim tarandı, {len(vocab)} farklı yüzey, {n_flag} tutarsız yüzey -> {a.out / 'tutarsizlik.csv'}")


if __name__ == "__main__":
    main()

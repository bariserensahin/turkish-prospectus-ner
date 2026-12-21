"""İki etiketleyicinin aynı birimlerdeki etiketlerinden çiftler arası katı span F1.

Girdi : iki ayrı INCEpTION dışa aktarım klasörü (CoNLL), manifest, split, corpus.
        Her iki tarafta da blok sırası manifestle aynıdır; tokenlar corpus ile
        doğrulanır (import_annotations.py ile aynı eşleme).
Çıktı : --out klasörüne (varsayılan data/annotation/agreement/, git dışı)
        - agreement_summary.md   : genel ve tür bazında F1, birim sayıları
        - disagreements.csv      : birim kimliği, token aralığı, yüzey, A ve B etiketi
                                  (metin içerir; depoya girmez)

Ölçüt: varlık = (başlangıç, bitiş, tür) üçlüsü; sınırlar ve tür birebir aynıysa
eşleşir (seqeval 'strict' ile aynı katılık). F1, A'yı altın, B'yi tahmin alır;
tersi de hesaplanıp asimetri kontrol edilir.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
SPLITS = DATA / "splits"
PROCESSED = DATA / "processed"
DEFAULT_OUT = DATA / "annotation" / "agreement"


def latest(pattern_dir: Path, pattern: str) -> Path:
    files = sorted(pattern_dir.glob(pattern))
    if not files:
        raise SystemExit(f"{pattern_dir} içinde {pattern} bulunamadı")
    return files[-1]


def parse_conll(path: Path) -> list[list[str]]:
    """CoNLL dosyasını etiket dizileri listesine çevirir (tokenları yok sayar;
    hizalama corpus tokenlarıyla yapılır)."""
    blocks, cur = [], []
    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            if cur:
                blocks.append(cur)
                cur = []
            continue
        if line.startswith("#") and "\t" not in line:
            # Yorum satırı. Korpusta yalın "#" token'ı var ("#\tO" satırı); sekme içeren satır token'dır.
            continue
        parts = line.split("\t")
        if len(parts) < 2:
            raise ValueError(f"{path.name}:{lineno} etiket sütunu yok: {line!r}")
        cur.append(parts[1].strip())
    if cur:
        blocks.append(cur)
    return blocks


def bio_spans(tags: list[str]) -> set[tuple[int, int, str]]:
    """BIO etiketlerinden (start, end_exclusive, type) kümeleri. IOB2 varsayılır;
    span başı olmayan I- yeni span sayılır (onarım değil, değerlendirme)."""
    spans, start, cur = set(), None, None
    types = {"ILAC", "ETKIN_MADDE", "HASTALIK", "YAN_ETKI", "DOZ", "SIKLIK_SURE", "YOL", "FORM"}
    for i, raw in enumerate(tags):
        t = f"B-{raw}" if raw in types else raw  # öneksiz tür adı span başı sayılır
        if t.startswith("B-") or (t.startswith("I-") and t[2:] != cur):
            if cur is not None:
                spans.add((start, i, cur))
            start, cur = i, t[2:] if t.startswith(("B-", "I-")) else t
        elif t == "O":
            if cur is not None:
                spans.add((start, i, cur))
                start, cur = None, None
    if cur is not None:
        spans.add((start, len(tags), cur))
    return spans


def load_side(exports: Path, manifest: dict, corpus: dict, kt_part: dict) -> dict[str, set]:
    """Bir etiketleyicinin dışa aktarımlarını {birim_id: span kümesi} olarak yükler."""
    out, seen = {}, set()
    files = sorted(exports.rglob("*.conll"))
    if not files:
        raise SystemExit(f"{exports} içinde .conll dosyası yok")
    for f in files:
        kid = f.stem
        ids = manifest.get(kid)
        if ids is None:
            raise SystemExit(f"{f}: manifest'te '{kid}' yok")
        blocks = parse_conll(f)
        if len(blocks) != len(ids):
            raise SystemExit(f"{f}: {len(blocks)} blok, manifest {len(ids)} birim bekliyor")
        for uid, tags in zip(ids, blocks):
            if uid in seen:
                raise SystemExit(f"{uid}: birden çok dosyada")
            if len(tags) != len(corpus.get(uid, [])):
                raise SystemExit(f"{uid}: etiket sayısı ({len(tags)}) corpus token sayısıyla uyuşmuyor")
            seen.add(uid)
            out[uid] = bio_spans(tags)
    return out


def keyed(side: dict[str, set], units: list[str]) -> set[tuple[str, int, int, str]]:
    """{birim: {(başlangıç, bitiş, tür)}} -> {(birim, başlangıç, bitiş, tür)}."""
    return {(u, *s) for u in units for s in side[u]}


def prf(gold: set, pred: set) -> tuple[float, float, float, int, int, int]:
    tp = len(gold & pred)
    p = tp / len(pred) if pred else 0.0
    r = tp / len(gold) if gold else 0.0
    f1 = 2 * p * r / (p + r) if p + r else 0.0
    return f1, p, r, tp, len(gold), len(pred)


def surface(tokens: list[str], span: tuple[int, int, str]) -> str:
    s, e, t = span
    return " ".join(tokens[s:e])


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--a", type=Path, required=True, help="A etiketleyicisinin dışa aktarım klasörü")
    ap.add_argument("--b", type=Path, required=True, help="B etiketleyicisinin dışa aktarım klasörü")
    ap.add_argument("--manifest", type=Path)
    ap.add_argument("--split", type=Path)
    ap.add_argument("--corpus", type=Path, default=PROCESSED / "corpus.jsonl")
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    a = ap.parse_args()

    manifest = json.loads((a.manifest or latest(SPLITS, "inception_manifest_*.json")).read_text(encoding="utf-8"))
    split = json.loads((a.split or latest(SPLITS, "split_*.json")).read_text(encoding="utf-8"))
    kt_part = {k: "test" for k in split["test"]} | {k: "pool" for k in split["pool"]}
    corpus = {}
    for line in a.corpus.open(encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            corpus[r["id"]] = r

    ga = load_side(a.a, manifest, {u: v["tokens"] for u, v in corpus.items()}, kt_part)
    gb = load_side(a.b, manifest, {u: v["tokens"] for u, v in corpus.items()}, kt_part)
    common = sorted(set(ga) & set(gb))
    only_a, only_b = sorted(set(ga) - set(gb)), sorted(set(gb) - set(ga))
    if only_a or only_b:
        print(f"UYARI: yalnız A'da {len(only_a)}, yalnız B'de {len(only_b)} birim var; "
              f"uyum {len(common)} ortak birim üzerinden", file=sys.stderr)

    # Genel ve yön bazında F1. Span'ler birim kimliğiyle birlikte sayılır: (birim, başlangıç, bitiş, tür).
    # Kimliksiz birleştirmede farklı birimlerdeki aynı (0, 1, ILAC) tek span'e iner ve uyum şişer.
    all_gold, all_pred = keyed(ga, common), keyed(gb, common)
    f1_ab, p_ab, r_ab, tp, ng, np_ = prf(all_gold, all_pred)
    f1_ba, p_ba, r_ba, *_ = prf(all_pred, all_gold)

    # Tür bazında F1 (her iki yönde simetrik sayılır: F1(A->B) ve F1(B->A) ortalaması)
    types = sorted({t for u in common for _, _, t in ga[u] | gb[u]})
    per_type = {}
    for t in types:
        g = {s for s in all_gold if s[3] == t}
        p = {s for s in all_pred if s[3] == t}
        f1a, _, _, *_ = prf(g, p)
        f1b, _, _, *_ = prf(p, g)
        per_type[t] = {"f1_ab": round(f1a, 4), "f1_ba": round(f1b, 4),
                       "f1": round((f1a + f1b) / 2, 4), "n_gold": len(g), "n_pred": len(p)}

    # Anlaşmazlık listesi: eşleşmeyen her span
    a.out.mkdir(parents=True, exist_ok=True)
    n_diff = 0
    with (a.out / "disagreements.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["unit_id", "start", "end", "tokens", "etiket_A", "etiket_B", "durum"])
        for uid in common:
            sa, sb = ga[uid], gb[uid]
            if sa == sb:
                continue
            n_diff += 1
            toks = corpus[uid]["tokens"]
            for s, e, t in sorted(sa - sb):
                ov = [x[2] for x in sb if x[0] < e and s < x[1]]
                w.writerow([uid, s, e, surface(toks, (s, e, t)), t, ";".join(ov) or "-", "yalniz_A"])
            for s, e, t in sorted(sb - sa):
                ov = [x[2] for x in sa if x[0] < e and s < x[1]]
                w.writerow([uid, s, e, surface(toks, (s, e, t)), ";".join(ov) or "-", t, "yalniz_B"])

    lines = [
        "# Uyum özeti", "",
        f"Ortak birim: {len(common)} (A: {len(ga)}, B: {len(gb)}; yalnız A: {len(only_a)}, yalnız B: {len(only_b)})",
        f"Farklı etiketlenen birim: {n_diff}",
        "",
        f"Genel katı span F1: A->B {f1_ab:.4f} (P {p_ab:.3f} / R {r_ab:.3f}) · "
        f"B->A {f1_ba:.4f} — simetrik ortalama {(f1_ab + f1_ba) / 2:.4f}",
        "",
        "## Tür bazında F1", "", "| Tür | F1 | A->B | B->A | A'daki varlık | B'deki varlık |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for t, v in per_type.items():
        lines.append(f"| {t} | {v['f1']:.4f} | {v['f1_ab']:.4f} | {v['f1_ba']:.4f} | {v['n_gold']} | {v['n_pred']} |")
    (a.out / "agreement_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\nÇıktılar -> {a.out} (metin içerir, depoya girmez)")


if __name__ == "__main__":
    main()

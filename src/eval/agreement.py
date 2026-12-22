"""İki etiketleyicinin aynı birimlerdeki etiketlerinden çiftler arası katı span F1.

Girdi : iki ayrı INCEpTION dışa aktarım klasörü (CoNLL), manifest, split, corpus.
        Her iki tarafta da blok sırası manifestle aynıdır; tokenlar corpus ile
        doğrulanır (import_annotations.py ile aynı eşleme).
Çıktı : --out klasörüne (varsayılan data/annotation/agreement/, git dışı)
        - agreement_summary.md   : genel ve tür bazında F1 (%95 güven aralığıyla), anlaşmazlık
                                  kategorileri, en sık karışan türler (metin içermez)
        - disagreements.csv      : her satır bir anlaşmazlık; kategori, A ve B'nin aralığı,
                                  metni ve etiketi, birimin tamamı (metin içerir; depoya girmez)

Ölçüt: varlık = (başlangıç, bitiş, tür) üçlüsü; sınırlar ve tür birebir aynıysa
eşleşir (seqeval 'strict' ile aynı katılık). F1, A'yı altın, B'yi tahmin alır;
F1 simetriktir, yön sonucu değiştirmez.

Güven aralığı: prospektüsler (KT) yerine koyarak yeniden çekilir (küme bootstrap'ı). Aynı
prospektüsün birimleri birbirine benzediği için birim çekmek aralığı olduğundan dar gösterir.

Anlaşmazlık kategorileri (eşleşmeyen span'ler birebir eşlenir):
  tur       : sınırlar aynı, tür farklı
  sinir     : tür aynı, sınırlar farklı ama örtüşüyor
  sinir+tur : örtüşüyor, hem sınır hem tür farklı
  kacirma   : yalnız bir tarafta etiketlenmiş

data/splits/skip_units.json'daki birimler hesaba girmez.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
SPLITS = DATA / "splits"
PROCESSED = DATA / "processed"
DEFAULT_OUT = DATA / "annotation" / "agreement"
sys.path.insert(0, str(ROOT / "src" / "data"))
from import_annotations import load_skip  # noqa: E402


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
    types = {"ILAC", "ETKIN_MADDE", "HASTALIK", "YAN_ETKI", "DOZ", "SIKLIK_SURE", "YOL", "FORM",
             "YARDIMCI_MADDE", "TEDAVI"}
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


def bootstrap_ci(ga: dict[str, set], gb: dict[str, set], units: list[str], typ: str | None = None,
                 n: int = 10000, seed: int = 0) -> tuple[float, float]:
    """Katı span F1 için %95 güven aralığı; KT'ler yerine koyarak çekilir. typ verilirse yalnız o tür."""
    kts = sorted({u.split("-")[0] for u in units})
    pos = {k: i for i, k in enumerate(kts)}
    c = np.zeros((len(kts), 2))  # KT başına [ortak span, A + B span toplamı]
    for u in units:
        a = {s for s in ga[u] if typ in (None, s[2])}
        b = {s for s in gb[u] if typ in (None, s[2])}
        c[pos[u.split("-")[0]]] += len(a & b), len(a) + len(b)
    idx = np.random.default_rng(seed).integers(0, len(kts), size=(n, len(kts)))
    both, total = c[idx].sum(1).T
    f1 = 2 * both[total > 0] / total[total > 0]  # türün hiç geçmediği çekimlerde F1 tanımsız
    return (float(np.percentile(f1, 2.5)), float(np.percentile(f1, 97.5))) if len(f1) else (float("nan"),) * 2


def classify(sa: set, sb: set) -> list[tuple[str, tuple | None, tuple | None]]:
    """Bir birimde eşleşmeyen span'leri birebir eşler: [(kategori, A span'i, B span'i)]."""
    left, right = sorted(sa - sb), sorted(sb - sa)
    pairs = []
    for a in left:
        for b in right:
            overlap = min(a[1], b[1]) - max(a[0], b[0])
            if overlap > 0:
                cat = "tur" if a[:2] == b[:2] else "sinir" if a[2] == b[2] else "sinir+tur"
                pairs.append((("tur", "sinir", "sinir+tur").index(cat), -overlap, a, b, cat))
    out, used_a, used_b = [], set(), set()
    for _, _, a, b, cat in sorted(pairs):
        if a not in used_a and b not in used_b:
            out.append((cat, a, b))
            used_a.add(a)
            used_b.add(b)
    out += [("kacirma", a, None) for a in left if a not in used_a]
    out += [("kacirma", None, b) for b in right if b not in used_b]
    return sorted(out, key=lambda x: (x[1] or x[2])[:2])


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
    ap.add_argument("--n-boot", type=int, default=10000)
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
    skip = load_skip()
    common = sorted((set(ga) & set(gb)) - skip)
    if not common:
        raise SystemExit("iki tarafın ortak birimi yok")
    only_a, only_b = sorted(set(ga) - set(gb)), sorted(set(gb) - set(ga))
    if only_a or only_b:
        print(f"UYARI: yalnız A'da {len(only_a)}, yalnız B'de {len(only_b)} birim var; "
              f"uyum {len(common)} ortak birim üzerinden", file=sys.stderr)

    # Span'ler birim kimliğiyle birlikte sayılır: (birim, başlangıç, bitiş, tür).
    # Kimliksiz birleştirmede farklı birimlerdeki aynı (0, 1, ILAC) tek span'e iner ve uyum şişer.
    all_a, all_b = keyed(ga, common), keyed(gb, common)
    f1, _, _, tp, na, nb = prf(all_a, all_b)
    lo, hi = bootstrap_ci(ga, gb, common, n=a.n_boot)
    n_kt = len({u.split("-")[0] for u in common})

    # Anlaşmazlık listesi
    a.out.mkdir(parents=True, exist_ok=True)
    cats, confusions, n_diff = Counter(), Counter(), 0
    with (a.out / "disagreements.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["unit_id", "kategori", "aralik_A", "metin_A", "etiket_A",
                    "aralik_B", "metin_B", "etiket_B", "birim_metni"])
        for uid in common:
            rows = classify(ga[uid], gb[uid])
            n_diff += bool(rows)
            toks = corpus[uid]["tokens"]
            for cat, sa, sb in rows:
                cats[cat] += 1
                confusions[(cat, sa[2] if sa else "-", sb[2] if sb else "-")] += 1
                side = [x for sp in (sa, sb)
                        for x in ((f"{sp[0]}-{sp[1]}", surface(toks, sp), sp[2]) if sp else ("", "", "-"))]
                w.writerow([uid, cat, *side, " ".join(toks)])

    n_dis = sum(cats.values())
    lines = [
        "# Uyum özeti", "",
        f"Ortak birim: {len(common)}, {n_kt} KT (A: {len(ga)}, B: {len(gb)}; yalnız A: {len(only_a)}, "
        f"yalnız B: {len(only_b)}; atlanan: {len((set(ga) & set(gb)) & skip)})",
        f"Farklı etiketlenen birim: {n_diff}",
        "",
        f"**Genel katı span F1: {f1:.4f}** (%95 GA {lo:.3f}–{hi:.3f}; KT düzeyinde bootstrap, {a.n_boot} çekim) · "
        f"ortak {tp} varlık, A {na}, B {nb}",
        "",
        "## Tür bazında F1", "", "| Tür | F1 | %95 GA | A'daki varlık | B'deki varlık |",
        "| --- | --- | --- | --- | --- |",
    ]
    for t in sorted({x[3] for x in all_a | all_b}):
        ft, _, _, _, ta, tb = prf({x for x in all_a if x[3] == t}, {x for x in all_b if x[3] == t})
        tlo, thi = bootstrap_ci(ga, gb, common, typ=t, n=a.n_boot)
        lines.append(f"| {t} | {ft:.4f} | {tlo:.3f}–{thi:.3f} | {ta} | {tb} |")
    lines += ["", f"## Anlaşmazlık kategorileri ({n_dis})", "", "| Kategori | Sayı | Oran |", "| --- | --- | --- |"]
    lines += [f"| {c} | {k} | %{100 * k / n_dis:.0f} |" for c, k in cats.most_common()]
    lines += ["", "## En sık 10 anlaşmazlık", "", "| Kategori | A | B | Sayı |", "| --- | --- | --- | --- |"]
    lines += [f"| {c} | {x} | {y} | {k} |" for (c, x, y), k in confusions.most_common(10)]
    if n_kt < 10:
        lines += ["", f"Not: yalnız {n_kt} KT var; güven aralığı bu kadar az kümeyle güvenilir değildir."]
    (a.out / "agreement_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\nÇıktılar -> {a.out} (disagreements.csv metin içerir, depoya girmez)")


if __name__ == "__main__":
    main()

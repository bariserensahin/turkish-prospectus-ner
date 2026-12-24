"""Sözlük taban çizgisi: katalogdaki ürün ve etkin madde adlarıyla en uzun eşleşme.

Ne yapar:
  - ILAC      : data/catalog/kt_catalog.csv "name" alanındaki tüm ürün adları ve bunların marka kısmı
                ("GLUCOTROL XL 5 MG TABLET" -> "GLUCOTROL XL"; metinde çoğunlukla yalnız bu geçer)
  - ETKIN_MADDE: data/catalog/kt_catalog.csv "element" + ruhsat listesindeki
                tek etkin madde adları
  - Her birim için token dizisinde en uzun sözlük eşleşmesi soldan sağa,
    çakışmasız uygulanır; eşleşme B-/I- etiketi üretir, gerisi O.
  - Karşılaştırma büyük/küçük harf ve I/İ duyarsızdır; marka adı yalnız büyük harfle başlıyorsa sayılır; kesme işaretli ek
    tokenları ('ı) her zaman O kalır — tokenizer zaten ayırıyor.

Çalıştırma (altın etiketler henüz yoksa yalnız tahmin yazılır):
  python src/models/run_dictionary.py                 # tahmin -> experiments/runs/prosp_dictionary_K0_s0/
  python src/models/run_dictionary.py --gold data/annotated/test.jsonl
                                                 # + metrics.json (seqeval strict)

Not: Yalnız ILAC ve ETKIN_MADDE için anlamlıdır; diğer türler hep O'dur.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src" / "data"))
from common import CATALOG_DIR, DATA, SPLITS, tokenize, tr_upper  # noqa: E402

# Ürün adında marka kısmını bitiren kelimeler (I/İ katlanmış). Havuza bakılarak seçildi, teste bakılmadı.
NAME_END = set("""FILM KAPLI TABLET TABLETI KAPSUL KAPSULU SERT YUMUSAK SURUP SUSPANSIYON SUSPANSIYONU ORAL KREM LIPOKREM JEL MERHEM
POMAT LOSYON SPREY DAMLA DAMLASI GOZ BURUN KULAK COZELTI COZELTISI STERIL ENJEKSIYONLUK ENJEKTABL INFUZYON INFUZYONLUK
KONSANTRE FLAKON AMPUL TOZ GRANUL SASE SUPOZITUAR OVUL VAJINAL REKTAL EFERVESAN CIGNEME DRAJE PASTIL ENTERIK UZATILMIS
KONTROLLU SUREKLI SALIMLI SALINIMLI MIKROPELLET INHALASYON INHALER NEBULIZASYON NEBULIZATOR TRANSDERMAL FLASTER DERI SAC
SAMPUAN KOPUK DISPERSIYON EMULSIYON LIYOFILIZE KULLANIMA HAZIR IV IM SC I.V. I.M. S.C. PEDIATRIK ICIN ICEREN MG ML MCG G
SAF SABA BP USP""".split())
_FOLD = str.maketrans("İÜÖŞÇĞ", "IUOSCG")


def latest(p: Path, pat: str) -> Path:
    return sorted(p.glob(pat))[-1]


def key(tokens: list[str]) -> tuple[str, ...]:
    return tuple(tr_upper(t).replace("İ", "I") for t in tokens)


def brand(name_tokens: list[str]) -> list[str]:
    """Ürün adının doz ve formdan önceki kısmı. İlk kelime her zaman alınır."""
    for i, t in enumerate(name_tokens):
        if i and (not any(c.isalpha() for c in t) or any(c.isdigit() for c in t)
                  or tr_upper(t).translate(_FOLD) in NAME_END):
            return name_tokens[:i]
    return name_tokens


def build_dicts() -> dict[tuple[str, ...], str]:
    """token-anahtarı -> varlık türü. Önce ILAC, sonra ETKIN_MADDE eklenir;
    çakışmada ILAC korunur (ilaç adı daha belirleyicidir). Yalnız etkin madde adından oluşan marka eklenmez."""
    d: dict[tuple[str, ...], str] = {}
    kt = CATALOG_DIR / "kt_catalog.csv"
    if kt.exists():
        for row in csv.DictReader(kt.open(encoding="utf-8")):
            for field, typ in (("name", "ILAC"), ("element", "ETKIN_MADDE")):
                toks = tokenize(row.get(field, ""))
                # Birleşik etkin maddeler ("A + B") tek anahtar olmasın
                if typ == "ETKIN_MADDE" and any(t in {"+", ",", "/"} for t in toks):
                    continue
                if len(toks) >= 1:
                    d.setdefault(key(toks), typ)
    brands = set()
    if kt.exists():
        for row in csv.DictReader(kt.open(encoding="utf-8")):
            b = brand(tokenize(row.get("name", "")))
            if b and any(len(t) > 2 and t.isalpha() for t in b):
                brands.add(key(b))
    ruhsat = CATALOG_DIR / "ruhsat.xlsx"
    if ruhsat.exists():
        import pandas as pd
        r = pd.read_excel(ruhsat, header=1, usecols=lambda c: str(c).strip() == "ETKİN MADDE")
        for v in r.iloc[:, 0].dropna().unique():
            toks = tokenize(str(v))
            if toks and not any(t in {"+", ",", "/"} for t in toks):
                d.setdefault(key(toks), "ETKIN_MADDE")
    for b in brands:
        d.setdefault(b, "ILAC")
    return d


def predict(tokens: list[str], lex: dict[tuple[str, ...], str], max_len: int) -> list[str]:
    tags = ["O"] * len(tokens)
    i = 0
    while i < len(tokens):
        hit = None
        for L in range(min(max_len, len(tokens) - i), 0, -1):
            typ = lex.get(key(tokens[i:i + L]))
            if typ and (typ != "ILAC" or tokens[i][:1].isupper()):
                hit = (L, typ)
                break
        if hit:
            L, typ = hit
            tags[i] = f"B-{typ}"
            for j in range(i + 1, i + L):
                tags[j] = f"I-{typ}"
            i += L
        else:
            i += 1
    return tags


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--gold", type=Path, help="data/annotated/test.jsonl; verilirse metrics.json yazılır")
    ap.add_argument("--corpus", type=Path, default=DATA / "processed" / "corpus.jsonl")
    ap.add_argument("--units", type=Path, help="varsayılan: splits/ içindeki son annotation_units_*.json")
    ap.add_argument("--out", type=Path, default=ROOT / "experiments" / "runs" / "prosp_dictionary_K0_s0",
                    help="ad collect.py kuralına uyar: <veri>_<model>_<K>_s<tohum>")
    a = ap.parse_args()

    units_p = a.units or latest(SPLITS, "annotation_units_*.json")
    units = json.loads(units_p.read_text(encoding="utf-8"))
    skip_f = SPLITS / "skip_units.json"
    skip = set(json.loads(skip_f.read_text(encoding="utf-8"))["units"]) if skip_f.exists() else set()
    test_ids = set(units["test"]) - skip

    corpus = {}
    for line in a.corpus.open(encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            if r["id"] in test_ids:
                corpus[r["id"]] = r
    missing = test_ids - set(corpus)
    if missing:
        print(f"UYARI: {len(missing)} test birimi corpus'ta yok", file=sys.stderr)

    lex = build_dicts()
    max_len = max(len(k) for k in lex)
    a.out.mkdir(parents=True, exist_ok=True)
    preds = []
    for uid in sorted(corpus):
        tags = predict(corpus[uid]["tokens"], lex, max_len)
        preds.append({"id": uid, "pred": tags})
    with (a.out / "predictions.jsonl").open("w", encoding="utf-8") as f:
        for p in preds:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")
    print(f"{len(preds)} test birimi için tahmin -> {a.out / 'predictions.jsonl'} (sözlük: {len(lex)} girdi)")

    if a.gold:
        from seqeval.metrics import f1_score, classification_report
        from seqeval.scheme import IOB2
        gold = {r["id"]: r["tags"] for r in
                (json.loads(l) for l in a.gold.open(encoding="utf-8") if l.strip())}
        common = [p for p in preds if p["id"] in gold]
        y_true = [gold[p["id"]] for p in common]
        y_pred = [p["pred"] for p in common]
        metrics = {
            "micro_f1": f1_score(y_true, y_pred, mode="strict", scheme=IOB2, average="micro"),
            "macro_f1": f1_score(y_true, y_pred, mode="strict", scheme=IOB2, average="macro"),
            **{k: str(v) if isinstance(v, Path) else v for k, v in vars(a).items()},
            "n_test": len(common), "model": "dictionary", "family": "dictionary", "data": "prosp", "k": 0, "seed": 0,
        }
        report = classification_report(y_true, y_pred, mode="strict", scheme=IOB2, output_dict=True)
        metrics["per_type"] = {k: v for k, v in report.items() if not k.endswith("avg")}
        (a.out / "metrics.json").write_text(json.dumps(metrics, indent=1, default=float, ensure_ascii=False), encoding="utf-8")
        print(f"mikro F1={metrics['micro_f1']:.4f} makro F1={metrics['macro_f1']:.4f} -> {a.out / 'metrics.json'}")


if __name__ == "__main__":
    main()

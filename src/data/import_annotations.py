"""INCEpTION dışa aktarımlarını (CoNLL 2002) modele hazır jsonl'e çevirir.

Girdi : data/annotation/exports/**/*.conll  (git dışı; etiketli metin içerir)
        data/splits/inception_manifest_vN.json (her KT dosyasındaki blok sırası = birim kimlikleri)
        data/splits/split_vN.json               (KT -> test/havuz)
        data/processed/corpus.jsonl            (birim -> tokenlar)
Çıktı : data/annotated/{pool,test}.jsonl (git dışı) — her satır {"id", "tokens", "tags"}
        train_encoder.py --data prosp bu dosyaları okur.

INCEpTION'dan beklenen dışa aktarım: her KT için bir <kt_id>.conll dosyası;
satırlar "token<TAB>etiket" ya da CoNLL 2002 standardı "token etiket"
(tek boşluk), bloklar boş satırla ayrılır, "#" ile başlayan yorum
satırları atlanır ("#\tO" ve "# O" gibi sekmeli/boşluklu satırlar
korpustaki yalın "#" token'ıdır, yorum sayılmaz). Dışa aktarım test/ ve pool/ alt klasörlerinde de
olabilir; hangi KT'nin hangi kümeye ait olduğu split dosyasından belirlenir,
klasör adına güvenilmez.

Kurallar:
- Blok sayısı manifestteki birim sayısıyla, token sayısı corpus'takiyle eşleşmeli.
- "I-X" span başında ya da "O"/başka türden sonra gelirse "B-X"'e onarılır,
  onarım sayısı raporlanır.
- Bilinmeyen etiket hata verir (sessizce O yapılmaz).
- Manifestte olup dışa aktarımı gelmeyen KT'ler uyarıyla atlanır (pilot
  aşamasında kısmi dışa aktarım normaldir).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
SPLITS = DATA / "splits"
PROCESSED = DATA / "processed"
DEFAULT_EXPORTS = DATA / "annotation" / "exports"
DEFAULT_OUT = DATA / "annotated"

LABEL_TYPES = ["ILAC", "ETKIN_MADDE", "HASTALIK", "YAN_ETKI", "DOZ", "SIKLIK_SURE", "YOL", "FORM",
               "YARDIMCI_MADDE", "TEDAVI"]
KNOWN_TAGS = {"O"} | {f"{p}-{t}" for p in ("B", "I") for t in LABEL_TYPES} | set(LABEL_TYPES)


def latest(pattern_dir: Path, pattern: str) -> Path:
    files = sorted(pattern_dir.glob(pattern))
    if not files:
        raise SystemExit(f"{pattern_dir} içinde {pattern} bulunamadı")
    return files[-1]


def load_skip(splits: Path = SPLITS) -> set[str]:
    """data/splits/skip_units.json'daki birimler (e-imza altbilgisi, bozuk metin): etiketlenmez, çıktıya girmez."""
    f = splits / "skip_units.json"
    return set(json.loads(f.read_text(encoding="utf-8"))["units"]) if f.exists() else set()


def parse_conll(path: Path) -> list[list[tuple[str, str]]]:
    """CoNLL dosyasını blok listesine çevirir. Her blok [(token, ham_etiket), ...]."""
    blocks, cur = [], []
    for lineno, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.rstrip("\n")
        if not line.strip():
            if cur:
                blocks.append(cur)
                cur = []
            continue
        if line.startswith("#") and "\t" not in line and len(line.split()) != 2:
            # Yorum satırı. Korpusta yalın "#" token'ı var ("#\tO" ya da "# O"
            # satırı); etiket sütunu taşıyan satır token'dır, yorum sayılmaz.
            continue
        if "\t" in line:
            parts = line.split("\t")
            if len(parts) < 2:
                raise ValueError(f"{path.name}:{lineno} etiket sütunu yok: {line!r}")
            cur.append((parts[0], parts[1].strip()))
        else:
            fields = line.split(None, 1)
            if len(fields) != 2 or (line.startswith("#") and fields[1].strip() not in KNOWN_TAGS):
                if line.startswith("#"):
                    continue
                raise ValueError(f"{path.name}:{lineno} etiket sütunu yok: {line!r}")
            cur.append((fields[0], fields[1].strip()))
    if cur:
        blocks.append(cur)
    return blocks


def repair_bio(tags: list[str]) -> tuple[list[str], int]:
    """BIO onarımı: span başı olmayan 'I-X' etiketlerini 'B-X'e çevirir.

    Düzeltme gereken durumlar: blok başında I-, 'O' sonrası I-, farklı türden
    sonra I- (yeni span başlamış demektir). Aynı türün I-'sine dokunulmaz.
    """
    out, fixed = [], 0
    prev_type = None
    for t in tags:
        if t.startswith("I-"):
            cur = t[2:]
            if prev_type != cur:
                t, fixed = f"B-{cur}", fixed + 1
            prev_type = cur
        elif t.startswith("B-"):
            prev_type = t[2:]
        elif t == "O":
            prev_type = None
        else:
            prev_type = None  # öneksiz tür adı aşağıda B-'ye çevrilir
        out.append(t)
    return out, fixed


def normalize_tag(tag: str) -> str:
    """Öneksiz tür adını (INCEpTION 'BIO'suz dışa aktarım) 'B-TUR'e çevirir."""
    if tag in LABEL_TYPES:
        return f"B-{tag}"
    return tag


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--exports", type=Path, default=DEFAULT_EXPORTS,
                    help="dışa aktarılan .conll dosyalarının klasörü")
    ap.add_argument("--manifest", type=Path, help="varsayılan: splits/ içindeki son inception_manifest_*.json")
    ap.add_argument("--split", type=Path, help="varsayılan: splits/ içindeki son split_*.json")
    ap.add_argument("--corpus", type=Path, default=PROCESSED / "corpus.jsonl")
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    a = ap.parse_args()

    manifest_p = a.manifest or latest(SPLITS, "inception_manifest_*.json")
    split_p = a.split or latest(SPLITS, "split_*.json")
    manifest = json.loads(manifest_p.read_text(encoding="utf-8"))
    split = json.loads(split_p.read_text(encoding="utf-8"))
    kt_part = {k: "test" for k in split["test"]} | {k: "pool" for k in split["pool"]}

    corpus = {}
    for line in a.corpus.open(encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            corpus[r["id"]] = r["tokens"]

    rows = {"test": [], "pool": []}
    seen_units = set()
    skip = load_skip(manifest_p.parent)
    n_files = n_blocks = n_fixed = n_skipped = 0
    files = sorted(a.exports.rglob("*.conll"))
    if not files:
        raise SystemExit(f"{a.exports} içinde .conll dosyası yok")
    for f in files:
        kid = f.stem
        if kid not in kt_part:
            raise SystemExit(f"{f}: '{kid}' split dosyasında yok (split: {split_p.name})")
        blocks = parse_conll(f)
        ids = manifest.get(kid)
        if ids is None:
            raise SystemExit(f"{f}: manifest'te ({manifest_p.name}) '{kid}' yok")
        if len(blocks) != len(ids):
            raise SystemExit(f"{f}: {len(blocks)} blok var, manifest {len(ids)} birim bekliyor")
        n_files += 1
        for uid, block in zip(ids, blocks):
            if uid in seen_units:
                raise SystemExit(f"{uid}: birden çok dosyada etiketlenmiş")
            tokens = [t for t, _ in block]
            gold = corpus.get(uid)
            if gold is None:
                raise SystemExit(f"{uid}: corpus'ta yok (birim kimliği hatalı olabilir)")
            if tokens != gold:
                n = next((i for i, (x, y) in enumerate(zip(tokens, gold)) if x != y), min(len(tokens), len(gold)))
                raise SystemExit(f"{uid}: tokenlar corpus ile uyuşmuyor (ilk fark ~konum {n}, "
                                 f"dışa aktarım {len(tokens)} token, corpus {len(gold)} token)")
            tags = [normalize_tag(t) for _, t in block]
            bad = [t for t in tags if t not in KNOWN_TAGS]
            if bad:
                raise SystemExit(f"{uid}: bilinmeyen etiket(ler): {sorted(set(bad))}")
            seen_units.add(uid)
            if uid in skip:
                n_skipped += 1
                continue
            tags, fixed = repair_bio(tags)
            n_fixed += fixed
            rows[kt_part[kid]].append({"id": uid, "tokens": gold, "tags": tags})
            n_blocks += 1

    missing = sorted(set(manifest) - {f.stem for f in files})
    if missing:
        print(f"UYARI: {len(missing)} KT'nin dışa aktarımı yok (atlanıyor): {', '.join(missing[:10])}"
              + (" ..." if len(missing) > 10 else ""), file=sys.stderr)

    a.out.mkdir(parents=True, exist_ok=True)
    for part, rs in rows.items():
        rs.sort(key=lambda r: r["id"])
        with (a.out / f"{part}.jsonl").open("w", encoding="utf-8") as fo:
            for r in rs:
                fo.write(json.dumps(r, ensure_ascii=False) + "\n")
        print(f"{part}.jsonl: {len(rs)} birim -> {a.out / (part + '.jsonl')}")
    print(f"toplam {n_blocks} birim, {n_files} dosya; BIO onarımı: {n_fixed} etiket; atlanan: {n_skipped} birim")


if __name__ == "__main__":
    main()

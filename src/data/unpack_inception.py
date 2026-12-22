"""INCEpTION proje yedeğini (zip) kişi başına bir klasöre açar.

INCEpTION'da: Settings -> Export -> "Export backup archive", Secondary format: CoNLL 2002.
Zip içindeki düzen: annotation/<belge>/<kullanıcı>.conll ve curation/<belge>/CURATION_USER.conll

Örnek:
  python src/data/unpack_inception.py pilot.zip --out data/annotation/exports/pilot
  -> data/annotation/exports/pilot/<kullanıcı>/<kt_id>.conll   (uyum: agreement.py --a ... --b ...)
  -> data/annotation/exports/pilot/_hakem/<kt_id>.conll        (hakem sonucu varsa)

INCEpTION alanları tek boşlukla ayırır; çıktı "token<TAB>etiket" olur. Birim sayısı ve tokenlar
korpusla karşılaştırılır; uymayan dosyada durur. Çıktı metin içerir, depoya girmez.
"""
from __future__ import annotations

import argparse
import json
import sys
import zipfile
from pathlib import Path, PurePosixPath

sys.path.insert(0, str(Path(__file__).resolve().parent))
from import_annotations import PROCESSED, SPLITS, latest  # noqa: E402

SYSTEM_USERS = {"project", "INITIAL_CAS"}  # INCEpTION'ın kendi ürettiği dosyalar


def to_blocks(text: str, where: str) -> list[list[tuple[str, str]]]:
    """"token etiket" satırlarını birimlere ayırır; ayraç boşluk ya da sekme olabilir."""
    blocks, cur = [], []
    for n, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            if cur:
                blocks.append(cur)
                cur = []
            continue
        parts = line.rstrip().rsplit(None, 1)
        if len(parts) != 2:
            raise SystemExit(f"{where}:{n} etiket sütunu yok: {line!r}")
        cur.append((parts[0], parts[1]))
    if cur:
        blocks.append(cur)
    return blocks


def unpack(archive: Path, out: Path, manifest: dict, corpus: dict) -> dict[str, dict[str, int]]:
    """{klasör adı: {kt_id: etiketli varlık sayısı}} döndürür."""
    stats: dict[str, dict[str, int]] = {}
    with zipfile.ZipFile(archive) as z:
        for name in sorted(z.namelist()):
            p = PurePosixPath(name)
            if len(p.parts) != 3 or p.parts[0] not in ("annotation", "curation") or p.suffix != ".conll":
                continue
            kid, user = PurePosixPath(p.parts[1]).stem, p.stem
            if user in SYSTEM_USERS:
                continue
            if any(c in user for c in '\\/:*?"<>|') or user.startswith("."):
                raise SystemExit(f"{name}: kullanıcı adı klasör adı olamaz")
            if kid not in manifest:
                raise SystemExit(f"{name}: manifest'te '{kid}' yok")
            blocks = to_blocks(z.read(name).decode("utf-8"), name)
            if len(blocks) != len(manifest[kid]):
                raise SystemExit(f"{name}: {len(blocks)} blok, manifest {len(manifest[kid])} birim bekliyor")
            for uid, b in zip(manifest[kid], blocks):
                if [t for t, _ in b] != corpus.get(uid):
                    raise SystemExit(f"{name}: {uid} tokenları korpusla uyuşmuyor")
            folder = "_hakem" if p.parts[0] == "curation" else user
            dst = out / folder / f"{kid}.conll"
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_text("\n".join("".join(f"{t}\t{g}\n" for t, g in b) for b in blocks),
                           encoding="utf-8", newline="\n")
            stats.setdefault(folder, {})[kid] = sum(g.startswith("B-") for b in blocks for _, g in b)
    if not stats:
        raise SystemExit(f"{archive}: içinde kişisel .conll yok. Dışa aktarırken Secondary format olarak "
                         "CoNLL 2002 seçildi mi?")
    return stats


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("archive", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    manifest = json.loads(latest(SPLITS, "inception_manifest_*.json").read_text(encoding="utf-8"))
    with (PROCESSED / "corpus.jsonl").open(encoding="utf-8") as f:
        corpus = {r["id"]: r["tokens"] for r in map(json.loads, filter(str.strip, f))}
    for user, kts in unpack(a.archive, a.out, manifest, corpus).items():
        print(f"{user}: {len(kts)} KT, {sum(kts.values())} varlık -> {a.out / user}")
        empty = [k for k, n in kts.items() if n == 0]
        if empty:
            print(f"  UYARI: hiç etiket olmayan KT: {', '.join(empty)}")


if __name__ == "__main__":
    main()

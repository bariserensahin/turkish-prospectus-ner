"""Etiketlenecek birimleri seçer: her KT'den bölüm kotalarına göre sabit sayıda birim.

Neden: 165 KT ~25 bin birim içeriyor; plan ~3.000 birim. Az KT'nin tamamını etiketlemek
yerine çok KT'den örneklemek ilaç ve ATC çeşitliliğini korur.

Kota (KT başına 18): giriş (0): 2 · ne için kullanılır (1): 3 · dikkat (2): 4 ·
nasıl kullanılır (3): 4 · yan etkiler (4): 4 · saklama (5): 1.
Bir bölümde yeterli birim yoksa eksik kalan sayı diğer bölümlerden tamamlanır.
4 tokendan kısa ya da 80 tokendan uzun birimler örneklenmez.

Çıktı (git içi, yalnız kimlik): data/splits/annotation_units_v1.json
"""
from __future__ import annotations

import argparse
import json
import random
from collections import defaultdict

from common import PROCESSED, SPLITS

QUOTA = {0: 2, 1: 3, 2: 4, 3: 4, 4: 4, 5: 1}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--version", default="v1")
    a = ap.parse_args()
    split = json.loads((SPLITS / f"split_{a.version}.json").read_text(encoding="utf-8"))
    part = {k: "test" for k in split["test"]} | {k: "pool" for k in split["pool"]}

    by_doc = defaultdict(lambda: defaultdict(list))
    for line in (PROCESSED / "corpus.jsonl").open(encoding="utf-8"):
        r = json.loads(line)
        if r["kt_id"] in part and 4 <= len(r["tokens"]) <= 80:
            by_doc[r["kt_id"]][r["section"]].append(r["id"])

    rng = random.Random(a.seed)
    chosen = {"test": [], "pool": []}
    for kid in sorted(by_doc):
        secs, picked = by_doc[kid], []
        for s, q in QUOTA.items():
            ids = sorted(secs.get(s, []))
            rng.shuffle(ids)
            picked += ids[:q]
        rest = sorted(set(i for ids in secs.values() for i in ids) - set(picked))
        rng.shuffle(rest)
        picked += rest[: sum(QUOTA.values()) - len(picked)]
        chosen[part[kid]] += sorted(picked)
    out = SPLITS / f"annotation_units_{a.version}.json"
    if out.exists():
        raise SystemExit(f"{out} zaten var; dondurulmuş örneklem üzerine yazılmaz. Yeni sürüm için --version kullanın.")
    out.write_text(json.dumps({"version": a.version, "seed": a.seed, "quota_per_kt": QUOTA, **chosen}, indent=1),
                   encoding="utf-8")
    print(f"test={len(chosen['test'])} birim, havuz={len(chosen['pool'])} birim -> {out}")


if __name__ == "__main__":
    main()

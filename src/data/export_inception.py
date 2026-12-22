"""Örneklenen birimleri (annotation_units_*.json) INCEpTION'a yüklenecek CoNLL 2002 dosyalarına çevirir (KT başına bir dosya).

Çıktı: data/annotation/inception_import/{test,pool}/<kt_id>.conll  (git dışı)
Her satır "token O" (CoNLL 2002 standardı: alanlar tek boşlukla ayrılır;
INCEpTION/DKPro okuyucusu sekme ayıracını varsayılan olarak tanımaz);
birimler arasında boş satır. INCEpTION'da biçim olarak
"CoNLL 2002" seçilir. Etiketler INCEpTION'da eklenir, sonra aynı biçimde dışa aktarılır.
"""
from __future__ import annotations

import json
from collections import defaultdict

from common import ANNOT_IN, PROCESSED, SPLITS


def main() -> None:
    units = json.loads(sorted(SPLITS.glob("annotation_units_*.json"))[-1].read_text(encoding="utf-8"))
    part = {u: "test" for u in units["test"]} | {u: "pool" for u in units["pool"]}
    docs, doc_part, order = defaultdict(list), {}, defaultdict(list)
    for line in (PROCESSED / "corpus.jsonl").open(encoding="utf-8"):
        r = json.loads(line)
        if r["id"] in part:
            docs[r["kt_id"]].append(r["tokens"])
            order[r["kt_id"]].append(r["id"])
            doc_part[r["kt_id"]] = part[r["id"]]
    for kid, unit_tokens in docs.items():
        d = ANNOT_IN / doc_part[kid]
        d.mkdir(parents=True, exist_ok=True)
        with (d / f"{kid}.conll").open("w", encoding="utf-8", newline="\n") as f:
            for toks in unit_tokens:
                f.write("\n".join(f"{t} O" for t in toks) + "\n\n")
    # Etiketli dosyalar geri alınırken her bloğun hangi birim olduğu bu sıradan bulunur (git içi)
    (SPLITS / f"inception_manifest_{units['version']}.json").write_text(
        json.dumps(order, indent=1, sort_keys=True), encoding="utf-8", newline="\n")
    print(f"{len(docs)} KT dosyası -> {ANNOT_IN}")


if __name__ == "__main__":
    main()

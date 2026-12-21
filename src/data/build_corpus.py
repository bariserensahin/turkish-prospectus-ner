"""KT metinlerini bölümlere ve birimlere (cümle ya da madde) ayırıp tokenlara böler.

Girdi : data/interim/text/*.txt, data/selection/selected_kt.csv
Çıktı : data/processed/corpus.jsonl (git dışı; metin içerir)
        data/interim/section_report.csv (hangi KT'de hangi bölüm bulundu)

Her satır: {"id", "kt_id", "drug", "element", "atc", "section", "text", "tokens"}

KT'ler standart beş bölüm taşır:
  1 nedir ve ne için kullanılır  2 kullanmadan önce dikkat edilmesi gerekenler
  3 nasıl kullanılır             4 olası yan etkiler nelerdir     5 saklanması
Baştaki içindekiler listesi atlanır; bölüm 1'den önceki giriş metni "0" olarak tutulur.
Yan etkiler madde işaretleriyle ve noktalama olmadan yazıldığı için madde işaretleri
birim sınırı sayılır.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
from collections import Counter

from common import DATA, PROCESSED, SELECTION_DIR, TEXT_DIR, tokenize

SECTION_PATTERNS = {
    # "nedir ve ne için" yanında "nedir ve niçin" varyantı da görülüyor (KT0146)
    1: r"nedir\s+ve\s+(?:ne\s+i[çc]in|ni[çc]in)\s+kullan[ıi]l[ıi]r",
    2: r"kullanmadan\s+[öo]nce\s+dikkat\s+edilmesi\s+gerekenler",
    # "nasıl kullanılır" yanında numarasız/eksik ekli "nasıl kullanır" da var (KT0003)
    3: r"nas[ıi]l\s+kullan[ıi](?:l[ıi])?r",
    4: r"olas[ıi]\s+yan\s+etkiler",
    5: r"saklanmas[ıi]",
}
BULLETS = "\uf0b7\u2022\u25cf\u25aa\u2023\u2219\uf0a7\uf0d8\uf076\u27a2"
BULLET_RE = re.compile(f"[{BULLETS}]")
# Cümle sınırı: . ! ? ve ardından büyük harf/rakam. Kısaltmalar ve ondalıklar korunur.
ABBR = r"(?<!\bvb\.)(?<!\börn\.)(?<!\bDr\.)(?<!\bProf\.)(?<!\bbkz\.)(?<!\byak\.)(?<!\bvs\.)"
SENT_RE = re.compile(ABBR + r"(?<=[.!?])\s+(?=[A-ZÇĞİÖŞÜ0-9\"(])")
MAX_REPEAT = 3  # aynı kalıp cümleden derlemde en çok bu kadar kalır


def find_sections(text: str) -> list[tuple[int, int]]:
    """(bölüm_no, başlangıç_indeksi) listesi. İçindekiler satırını atlar."""
    found, pos = [], 0
    for n in range(1, 6):
        head = re.compile(rf"(?m)(?:^|(?<=\s)){n}\s*[.)]\s*.{{0,80}}?{SECTION_PATTERNS[n]}", re.IGNORECASE)
        nxt = re.compile(rf"{n + 1}\s*[.)]\s*.{{0,80}}?{SECTION_PATTERNS[n + 1]}", re.IGNORECASE) if n < 5 else None
        for m in head.finditer(text, pos):
            # İçindekiler: hemen ardından bir sonraki başlık geliyorsa bu gerçek bölüm değildir
            if nxt and nxt.search(text[m.end(): m.end() + 120]):
                continue
            found.append((n, m.start()))
            pos = m.end()
            break
    return found


def clean(text: str) -> str:
    text = text.replace("\r", "").replace("\f", "\n")
    text = re.sub(r"-\n(?=[a-zçğıöşü])", "", text)          # satır sonu tireleri
    text = re.sub(r"(?m)^\s*\d+\s*/\s*\d+\s*$", "", text)    # sayfa numaraları "3/7"
    text = re.sub(r"[ \t]+", " ", text)
    return text


def units(section_text: str) -> list[str]:
    out = []
    for para in re.split(r"\n\s*\n|\n(?=\s*[" + BULLETS + r"])", section_text):
        para = " ".join(para.split())
        for piece in BULLET_RE.split(para):
            piece = piece.strip(" -–\u2013")
            for sent in SENT_RE.split(piece):
                sent = sent.strip()
                if not (len(sent) >= 3 and re.search(r"\w", sent)):
                    continue
                # PDF satır kırılmasıyla kopan parça: kapanmamış ")" ile başlıyorsa öncekine eklenir
                if out and sent.count(")") > sent.count("(") and out[-1].count("(") > out[-1].count(")"):
                    out[-1] = f"{out[-1]} {sent}"
                else:
                    out.append(sent)
    return out


def key(s: str) -> str:
    return re.sub(r"\W+", " ", re.sub(r"\d+", "0", s.lower())).strip()


def main() -> None:
    meta = {r["kt_id"]: r for r in csv.DictReader((SELECTION_DIR / "selected_kt.csv").open(encoding="utf-8"))}
    PROCESSED.mkdir(parents=True, exist_ok=True)
    seen, report, records = Counter(), [], []
    for txt in sorted(TEXT_DIR.glob("*.txt")):
        kid = txt.stem
        raw = clean(txt.read_text(encoding="utf-8", errors="replace"))
        secs = find_sections(raw)
        report.append({"kt_id": kid, "sections_found": "".join(str(n) for n, _ in secs)})
        bounds = [(0, 0)] + secs + [(None, len(raw))]
        for (n, start), (_, end) in zip(bounds[:-1], bounds[1:]):
            if n == 0 and secs:
                end = secs[0][1]
            for u in units(raw[start:end]):
                k = key(u)
                seen[k] += 1
                if seen[k] > MAX_REPEAT:
                    continue
                m = meta.get(kid, {})
                records.append({"kt_id": kid, "drug": m.get("name", ""), "element": m.get("element", ""),
                                "atc": m.get("atc", ""), "section": n, "text": u, "tokens": tokenize(u)})
    # Kararlı kimlik: KT + bölüm + metin özeti (betik sırası değişse de aynı birim aynı kimliği alır)
    used = Counter()
    for r in records:
        base = f"{r['kt_id']}-s{r['section']}-{hashlib.sha1(r['text'].encode('utf-8')).hexdigest()[:8]}"
        used[base] += 1
        r["id"] = base if used[base] == 1 else f"{base}-{used[base]}"
    with (PROCESSED / "corpus.jsonl").open("w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps({"id": r.pop("id"), **r}, ensure_ascii=False) + "\n")
    with (DATA / "interim" / "section_report.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["kt_id", "sections_found"])
        w.writeheader()
        w.writerows(report)
    full = sum(r["sections_found"] == "12345" for r in report)
    print(f"{len(report)} KT, 5 bölümü de bulunan: {full}; birim sayısı: {len(records)}; "
          f"token: {sum(len(r['tokens']) for r in records)}")
    print("Bölüm başına birim:", dict(sorted(Counter(r["section"] for r in records).items())))


if __name__ == "__main__":
    main()

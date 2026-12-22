"""KT başına görev, etiketleyici ve etiket kaynağını belirler (docs/pr_plani.md düzeni).

Girdi : data/annotation/assignments_v1.csv (üç kişilik ilk atama), data/splits/split_v2.json,
        data/annotation/pilot_v1.txt
Çıktı : data/annotation/assignments.csv, data/annotation/alistirma_v1.txt

Görevler:
  alistirma     10 havuz KT'si; ön etiket/düzeltme + insan denetimi. (Sonradan katılan önce bunları görmeden yapar.) Her yeni etiketleyici önce bunları yapar.
  olcum, olcum2 3'er havuz KT'si; alıştırmadan sonra iki kişi birbirini görmeden etiketler (uyum ölçümü).
  test          52 test KT'si; elle. 29'unun ikinci etiketleyicisi var (A ve B katılınca).
  havuz_denetim 40 havuz KT'si; ön etiket + insan denetimi.
  havuz_model   63 havuz KT'si; yalnız ön etiket, ana deneylere girmez.

Alıştırma KT'leri, model etiketleri daha önce dolaşan 20 pilot KT'sinden ve kılavuzda örnek olan
10 KT'den seçilmez. Seçimler sabit tohumla, ATC gruplarına dönüşümlü yapılır.
"""
from __future__ import annotations

import csv
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ANN = ROOT / "data" / "annotation"
SEED = 13
N_PRACTICE, N_REVIEW, N_MEASURE = 10, 40, 3  # ölçüm KT'leri denetim payından alınır
GUIDELINE_KTS = {"KT0001", "KT0014", "KT0027", "KT0040", "KT0052", "KT0076", "KT0123", "KT0136", "KT0147", "KT0159"}
KAYNAK = {"alistirma": "denetlenmis", "olcum": "elle", "olcum2": "elle", "test": "elle", "havuz_denetim": "denetlenmis", "havuz_model": "model"}
COLS = ["kt_id", "ilac", "atc1", "bolum", "gorev", "kaynak", "etiketleyici1", "etiketleyici2", "hakem"]


def pick_balanced(kts: list[str], atc: dict[str, str], n: int, rng: random.Random) -> list[str]:
    """ATC gruplarını rastgele sırayla dolaşıp her turda gruptan bir KT alır."""
    groups: dict[str, list[str]] = {}
    for k in sorted(kts):
        groups.setdefault(atc[k], []).append(k)
    order = sorted(groups)
    rng.shuffle(order)
    for g in order:
        rng.shuffle(groups[g])
    out: list[str] = []
    while len(out) < n:
        before = len(out)
        for g in order:
            if groups[g] and len(out) < n:
                out.append(groups[g].pop())
        if len(out) == before:
            raise ValueError(f"{n} KT istendi, {len(out)} var")
    return sorted(out)


def second_annotators(v1_test: list[dict]) -> dict[str, tuple[str, str]]:
    """Çift etiketli KT -> (ikinci etiketleyici, hakem). Birinci etiketleyici her zaman C."""
    out, load = {}, {"A": 0, "B": 0}
    double = [r for r in v1_test if r["etiketleyici2"]]
    # Önce C'nin zaten eşleştiği KT'ler, sonra A-B KT'leri yükü az olana
    for r in sorted(double, key=lambda r: ("C" not in (r["etiketleyici1"], r["etiketleyici2"]), r["kt_id"])):
        pair = {r["etiketleyici1"], r["etiketleyici2"]} - {"C"}
        who = pair.pop() if len(pair) == 1 else min(load, key=lambda p: (load[p], p))
        load[who] += 1
        out[r["kt_id"]] = (who, "B" if who == "A" else "A")
    return out


def build(v1: list[dict], drugs: dict[str, dict], split: dict, pilot: set[str]) -> list[dict]:
    atc = {k: d["atc1"] for k, d in drugs.items()}
    rng = random.Random(SEED)
    pool = set(split["pool"])
    practice = set(pick_balanced(sorted(pool - pilot - GUIDELINE_KTS), atc, N_PRACTICE, rng))
    review = set(pick_balanced(sorted(pool - practice), atc, N_REVIEW, rng))
    measure = set(pick_balanced(sorted(review - pilot - GUIDELINE_KTS), atc, N_MEASURE, rng))
    measure2 = set(pick_balanced(sorted(review - measure - pilot - GUIDELINE_KTS), atc, N_MEASURE, rng))
    second = second_annotators([r for r in v1 if r["bolum"] == "test"])
    rows = []
    for k in sorted(split["test"] + split["pool"]):
        gorev = ("test" if k not in pool else "alistirma" if k in practice
                 else "olcum" if k in measure else "olcum2" if k in measure2 else "havuz_denetim" if k in review else "havuz_model")
        e2, h = second.get(k, ("", ""))
        rows.append({"kt_id": k, "ilac": drugs[k]["ilac"], "atc1": atc[k], "bolum": "pool" if k in pool else "test",
                     "gorev": gorev, "kaynak": KAYNAK[gorev],
                     "etiketleyici1": "" if gorev == "havuz_model" else "C", "etiketleyici2": e2, "hakem": h})
    return rows


def read_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def main() -> None:
    v1 = read_csv(ANN / "assignments_v1.csv")
    split = json.loads((ROOT / "data/splits/split_v2.json").read_text(encoding="utf-8"))
    drugs = {r["kt_id"]: {"ilac": " ".join(r["name"].split()), "atc1": r["atc1"]}
             for r in read_csv(ROOT / "data/selection/selected_kt.csv")}
    rows = build(v1, drugs, split, set((ANN / "pilot_v1.txt").read_text(encoding="utf-8").split()))
    with (ANN / "assignments.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, COLS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    practice = [r["kt_id"] for r in rows if r["gorev"] == "alistirma"]
    (ANN / "alistirma_v1.txt").write_text("\n".join(practice) + "\n", encoding="utf-8", newline="\n")
    for g in KAYNAK:
        print(f"{g:14} {sum(r['gorev'] == g for r in rows)}")
    print("çift etiket:", {p: sum(r["etiketleyici2"] == p for r in rows) for p in "AB"})
    print("alıştırma:", " ".join(practice))


if __name__ == "__main__":
    main()

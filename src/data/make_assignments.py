"""KT başına görev, etiketleyici ve etiket kaynağını belirler (docs/pr_plani.md düzeni).

Girdi : data/annotation/assignments_v1.csv (üç kişilik ilk atama), data/splits/split_v2.json,
        data/annotation/pilot_v1.txt
Çıktı : data/annotation/assignments.csv, data/annotation/alistirma_v1.txt

Görevler:
  alistirma   10 havuz KT'si; denetlenmiş. Her yeni etiketleyici önce bunları görmeden etiketler.
  olcum       3 havuz KT'si; Barış'ın denetlenmiş etiketleri cevap anahtarı. A ve B alıştırmadan sonra görmeden etiketler.
  test        52 test KT'si; elle. 15'i C'nin, 37'si A'nın. 29'unun ikinci etiketleyicisi B.
  havuz       37 havuz KT'si; elle, A.
  havuz_yedek 63 havuz KT'si; şimdilik etiketlenmez.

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
N_PRACTICE, N_REVIEW, N_MEASURE, N_C_TEST = 10, 40, 3, 15  # ölçüm KT'leri 40'ın içinden alınır
GUIDELINE_KTS = {"KT0001", "KT0014", "KT0027", "KT0040", "KT0052", "KT0076", "KT0123", "KT0136", "KT0147", "KT0159"}
KAYNAK = {"alistirma": "denetlenmis", "olcum": "denetlenmis", "test": "elle", "havuz": "elle", "havuz_yedek": ""}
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


def test_annotators(double: set[str], atc: dict[str, str], rng: random.Random) -> dict[str, tuple[str, str, str]]:
    """Çift etiketli test KT'si -> (birinci, ikinci, hakem). N_C_TEST tanesi C'nin, kalanı A'nın; ikinci hep B."""
    mine = set(pick_balanced(sorted(double), atc, N_C_TEST, rng))
    return {k: ("C", "B", "A") if k in mine else ("A", "B", "C") for k in double}


def build(v1: list[dict], drugs: dict[str, dict], split: dict, pilot: set[str]) -> list[dict]:
    atc = {k: d["atc1"] for k, d in drugs.items()}
    rng = random.Random(SEED)
    pool = set(split["pool"])
    practice = set(pick_balanced(sorted(pool - pilot - GUIDELINE_KTS), atc, N_PRACTICE, rng))
    review = set(pick_balanced(sorted(pool - practice), atc, N_REVIEW, rng))
    measure = set(pick_balanced(sorted(review - pilot - GUIDELINE_KTS), atc, N_MEASURE, rng))
    double = {r["kt_id"] for r in v1 if r["bolum"] == "test" and r["etiketleyici2"]}
    test = test_annotators(double, atc, rng)
    rows = []
    for k in sorted(split["test"] + split["pool"]):
        gorev = ("test" if k not in pool else "alistirma" if k in practice
                 else "olcum" if k in measure else "havuz" if k in review else "havuz_yedek")
        who = {"alistirma": ("C", "", ""), "olcum": ("C", "", ""), "havuz_yedek": ("", "", "")}
        e1, e2, h = test.get(k) or who.get(gorev, ("A", "", ""))
        rows.append({"kt_id": k, "ilac": drugs[k]["ilac"], "atc1": atc[k], "bolum": "pool" if k in pool else "test",
                     "gorev": gorev, "kaynak": KAYNAK[gorev],
                     "etiketleyici1": e1, "etiketleyici2": e2, "hakem": h})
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
    for p in "ABC":
        print(p, {g: n for g in ("test", "havuz") if (n := sum(r["gorev"] == g and p in (r["etiketleyici1"], r["etiketleyici2"])
                                                              for r in rows))}, "hakem", sum(r["hakem"] == p for r in rows))
    print("alıştırma:", " ".join(practice))


if __name__ == "__main__":
    main()

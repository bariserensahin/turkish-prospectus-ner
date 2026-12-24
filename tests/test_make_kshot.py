import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "data"))

from make_kshot import KS, SEEDS, entity_types, greedy_kshot  # noqa: E402


def _rows():
    rows = []
    for i in range(30):
        tags = ["B-PER", "I-PER", "O"] if i % 3 else ["B-LEG", "O", "B-PER"]
        if i % 10 == 0:
            tags = ["B-CA", "O", "B-PER"]
        rows.append({"id": f"s{i}", "tokens": ["a", "b", "c"], "tags": tags})
    return rows


def test_entity_types_counts_spans_not_tokens():
    assert entity_types(["B-PER", "I-PER", "O", "B-LEG"]) == ["PER", "LEG"]
    assert entity_types(["I-PER", "I-PER", "B-PER"]) == ["PER", "PER"]  # başıboş I- yeni varlık
    assert entity_types(["B-PER", "I-LEG"]) == ["PER", "LEG"]


def test_every_type_reaches_k():
    for k in (1, 2, 3):
        ids, counts = greedy_kshot(_rows(), k, seed=1)
        assert all(counts[t] >= k for t in ("PER", "LEG", "CA"))
        assert len(ids) == len(set(ids))


def test_same_seed_same_subset_and_seeds_differ():
    assert greedy_kshot(_rows(), 2, seed=1)[0] == greedy_kshot(_rows(), 2, seed=1)[0]
    assert len({tuple(greedy_kshot(_rows(), 2, seed=s)[0]) for s in range(1, 6)}) > 1


def test_rare_type_is_sampled_first():
    ids, _ = greedy_kshot(_rows(), 1, seed=3)
    assert ids[0] in {"s0", "s10", "s20"}  # CA yalnız bu cümlelerde


def test_prosp_subsets_in_repo():
    """Depodaki 20 prospektüs alt kümesi: her tür K'ya ulaşır, yalnız havuz KT'leri vardır, tohumlar farklıdır."""
    root = Path(__file__).resolve().parents[1]
    pool = set(json.loads((root / "data/splits/data_v1.json").read_text(encoding="utf-8"))["dosyalar"]["pool"]["kt_listesi"])
    for k in KS["prosp"]:
        subsets = [json.loads((root / f"experiments/splits/prosp_K{k}_seed{s}.json").read_text(encoding="utf-8"))
                   for s in SEEDS]
        for d in subsets:
            assert len(d["counts"]) == 10 and min(d["counts"].values()) >= k
            assert len(d["ids"]) == len(set(d["ids"])) == d["n_sentences"]
            assert {i.split("-")[0] for i in d["ids"]} <= pool
        assert len({tuple(d["ids"]) for d in subsets}) == len(SEEDS)

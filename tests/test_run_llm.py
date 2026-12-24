import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "models"))
from run_llm import build_messages, dev_rows, gold_entities  # noqa: E402

POOL = [{"id": f"K{i}", "tokens": ["a"], "tags": ["O"]} for i in range(30)]


def test_dev_rows_fixed_and_disjoint_from_demos():
    a = dev_rows(POOL, 10, {"K1", "K2"}, {f"K{i}" for i in range(20)})
    assert a == dev_rows(list(reversed(POOL)), 10, {"K1", "K2"}, {f"K{i}" for i in range(20)})
    ids = {r["id"] for r in a}
    assert len(ids) == 10 and not ids & {"K1", "K2"} and ids <= {f"K{i}" for i in range(20)}


def test_demo_becomes_user_assistant_pair():
    d = {"tokens": ["PAROL", "alın"], "tags": ["B-ILAC", "O"]}
    assert gold_entities(d) == [{"metin": "PAROL", "tur": "ILAC"}]
    m = build_messages("ilaç", {"ILAC": {"tanim": "ad"}}, [d], ["x"])
    assert [x["role"] for x in m] == ["system", "user", "assistant", "user"]

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "models"))
from run_llm_matrix import done, jobs  # noqa: E402


def test_seed_by_seed():
    assert jobs([1, 5], [1, 2]) == [(1, 1), (5, 1), (1, 2), (5, 2)]


def test_done_needs_same_context(tmp_path):
    assert not done(tmp_path, 8192)
    (tmp_path / "metrics.json").write_text(json.dumps({"num_ctx": 4096}), encoding="utf-8")
    assert not done(tmp_path, 8192)
    assert done(tmp_path, 4096)

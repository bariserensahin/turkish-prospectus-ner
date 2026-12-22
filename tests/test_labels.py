"""configs/labels_*.json testleri: türler veriyle aynı, adlar benzersiz, LLM promptu kurulabiliyor."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src" / "data"))
sys.path.insert(0, str(ROOT / "src" / "models"))
from import_annotations import LABEL_TYPES  # noqa: E402
from run_llm import DATA, build_messages, schema  # noqa: E402


def load(data: str) -> dict:
    return json.loads((ROOT / f"configs/labels_{data}.json").read_text(encoding="utf-8"))["types"]


def test_prosp_types_match_annotation_schema():
    assert list(load("prosp")) == LABEL_TYPES


@pytest.mark.parametrize("data", ["tlner", "prosp"])
def test_names_are_unique_and_prompt_builds(data):
    types = load(data)
    for lang in ("tr", "en"):  # run_gliner adı türe geri çevirir; yinelenen ad türü ezer
        assert len({v[lang] for v in types.values()}) == len(types)
    msgs = build_messages(DATA[data]["domain"], types, [], ["Deneme", "cümlesi"])
    assert all(f"- {t}: {v['tanim']}" in msgs[0]["content"] for t, v in types.items())
    assert schema(list(types))["properties"]["varliklar"]["items"]["properties"]["tur"]["enum"] == list(types)

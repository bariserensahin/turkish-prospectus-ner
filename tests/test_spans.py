import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "eval"))

from spans import char_spans_to_bio, join_tokens, spans_to_bio, surface_to_bio  # noqa: E402

TOKS = ["5320", "sayılı", "Yasa", "’", "nın", "8", "/", "1", ".", "maddesi", "uyarınca", "davalı"]


def test_join_offsets():
    text, offs = join_tokens(["ab", "c"])
    assert text == "ab c" and offs == [(0, 2), (3, 4)]


def test_exact_char_span():
    text, offs = join_tokens(TOKS)
    s = text.index("davalı")
    tags, st = char_spans_to_bio(TOKS, [{"start": s, "end": s + 6, "label": "ROLE", "score": 0.9}])
    assert tags[-1] == "B-ROLE" and st == {"exact": 1, "expanded": 0}


def test_partial_char_span_expands_to_tokens():
    text, _ = join_tokens(TOKS)
    s = text.index("sayılı") + 2  # kelimenin ortasından başlıyor
    tags, st = char_spans_to_bio(TOKS, [{"start": s, "end": text.index("Yasa") + 4, "label": "LEG"}])
    assert tags[1:3] == ["B-LEG", "I-LEG"] and st["expanded"] == 1


def test_overlap_keeps_higher_score():
    tags, _ = char_spans_to_bio(["a", "b", "c"], [
        {"start": 0, "end": 3, "label": "X", "score": 0.6},
        {"start": 2, "end": 5, "label": "Y", "score": 0.9}])
    assert tags == ["O", "B-Y", "I-Y"]


def test_spans_to_bio_skips_overlap():
    assert spans_to_bio(4, [(0, 2, "A"), (1, 3, "B"), (3, 4, "C")]) == ["B-A", "I-A", "O", "B-C"]


def test_surface_ignores_spacing_and_apostrophe():
    tags, st = surface_to_bio(TOKS, [{"metin": "5320 sayılı Yasa'nın 8/1. maddesi", "tur": "LEG"}])
    assert tags[:10] == ["B-LEG"] + ["I-LEG"] * 9 and st == {"matched": 1, "unmatched": 0}


def test_surface_repeated_mentions_left_to_right():
    toks = ["davalı", "ve", "davalı"]
    tags, st = surface_to_bio(toks, [{"metin": "davalı", "tur": "ROLE"}, {"metin": "Davalı", "tur": "ROLE"}])
    assert tags == ["B-ROLE", "O", "B-ROLE"] and st["matched"] == 2


def test_surface_hallucination_counted():
    tags, st = surface_to_bio(["a", "b"], [{"metin": "yok", "tur": "PER"}, {"metin": "", "tur": "PER"}])
    assert tags == ["O", "O"] and st == {"matched": 0, "unmatched": 2}

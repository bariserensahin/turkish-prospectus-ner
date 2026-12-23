"""Etiketleme sayfasının sunucusu: kaydet/oku, uyum betiğiyle ortak biçim, korumalar."""
from __future__ import annotations

import json
import sys
import threading
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src" / d) for d in ("annotate", "data", "eval")]
import agreement as ag  # noqa: E402
import server as sv  # noqa: E402

UNITS = {"KT0001": [("u1", 1, ["Doz", "#", "2", "tablet"]), ("u2", 4, ["Bulantı"]), ("u3", 5, ["imza"])]}
SPANS = [[[2, 4, "DOZ"]], [[0, 1, "YAN_ETKI"]], []]


@pytest.fixture
def store(tmp_path):
    return sv.Store(tmp_path / "C", UNITS, {"KT0001": "DENEME"}, {"u3"})


def save(store, spans=SPANS, surum=0, durum="suruyor"):
    return store.save("KT0001", spans, durum, 90, "not", surum)


def test_save_and_load_round_trip(store):
    assert store.load("KT0001")["durum"] == "yeni"
    assert save(store)["surum"] == 1
    d = store.load("KT0001")
    assert [u["spans"] for u in d["birimler"]] == SPANS
    assert (d["saniye"], d["not"], d["durum"], d["birimler"][2]["atla"]) == (90, "not", "suruyor", True)
    assert ag.parse_conll(store.folder / "KT0001.conll") == [["O", "O", "B-DOZ", "I-DOZ"], ["B-YAN_ETKI"], ["O"]]


def test_adjacent_same_type_entities_stay_separate():
    assert sv.tags_to_spans(sv.spans_to_tags([[0, 1, "DOZ"], [1, 3, "DOZ"]], 3)) == [[0, 1, "DOZ"], [1, 3, "DOZ"]]


@pytest.mark.parametrize("bad", [
    [[[0, 5, "DOZ"]], [], []], [[[0, 2, "DOZ"], [1, 3, "FORM"]], [], []], [[[0, 1, "X"]], [], []],
    [[], [], [[0, 1, "DOZ"]]], [[], []]])
def test_bad_spans_do_not_change_files(store, bad):
    save(store)
    before = (store.folder / "KT0001.conll").read_bytes()
    with pytest.raises(ValueError):
        save(store, bad, surum=1)
    assert (store.folder / "KT0001.conll").read_bytes() == before


def test_stale_tab_cannot_overwrite(store):
    save(store)
    with pytest.raises(RuntimeError):
        save(store, [[], [], []], surum=0)
    assert store.load("KT0001")["birimler"][0]["spans"] == SPANS[0]


def test_other_sites_cannot_read_or_write(store):
    srv = ThreadingHTTPServer(("127.0.0.1", 0), sv.make_handler(store, "t"))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}/api/kt/KT0001"
    body = json.dumps({"spans": SPANS, "durum": "suruyor", "saniye": 1, "not": "", "surum": 0}).encode()

    def code(headers, data=None):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, data, headers), timeout=5).status
        except urllib.error.HTTPError as e:
            return e.code
    try:
        js = {"Content-Type": "application/json"}
        assert code({**js, "Origin": "https://kotu.example"}, body) == 403
        assert code({"Content-Type": "text/plain"}, body) == 403
        assert code({"Host": "kotu.example"}) == 403
        assert code(js, body) == 200 and code(js, body) == 409 and code({}) == 200
    finally:
        srv.shutdown()
        srv.server_close()


def test_second_server_on_same_port_is_refused(store):
    first = sv.Server(("127.0.0.1", 0), sv.make_handler(store, "t"))
    try:
        with pytest.raises(OSError):
            sv.Server(first.server_address, sv.make_handler(store, "t"))
    finally:
        first.server_close()


def test_everyone_gets_practice_and_measurement(tmp_path, monkeypatch):
    """Alıştırma ve ölçüm herkese açık; test ve havuz yalnız atanan kişiye."""
    rows = list(sv.csv.DictReader((sv.ROOT / "data/annotation/assignments.csv").open(encoding="utf-8", newline="")))
    manifest = sv.json.loads(sv.latest(sv.SPLITS, "inception_manifest_*.json").read_text(encoding="utf-8"))
    corpus = [{"id": u, "section": "s", "tokens": ["x"]} for r in rows for u in manifest[r["kt_id"]]]
    (tmp_path / "corpus.jsonl").write_text("\n".join(map(sv.json.dumps, corpus)), encoding="utf-8")
    monkeypatch.setattr(sv, "PROCESSED", tmp_path)
    n = {(k, g): len(sv.load_store(k, g, tmp_path).units) for k in "ABC" for g in ("alistirma", "olcum", "test")}
    assert [n[k, "alistirma"] for k in "ABC"] == [10] * 3 and [n[k, "olcum"] for k in "ABC"] == [3] * 3
    assert [n[k, "test"] for k in "ABC"] == [15, 15, 15]

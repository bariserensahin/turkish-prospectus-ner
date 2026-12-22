"""import_annotations.py birim testleri. Çalıştırma: python -m unittest tests.test_import_annotations -v"""
from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src" / "data"))
import import_annotations as ia  # noqa: E402

KT = "KT9999"
UIDS = [f"{KT}-s1-aa", f"{KT}-s1-bb"]
TOKENS = [["Aspirin", "ağrı", "için"], ["Günde", "1", "tablet"]]


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")


class ImportTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        d = Path(self.tmp.name)
        self.exports = d / "exports"
        self.exports.mkdir()
        splits = d / "splits"
        splits.mkdir()
        processed = d / "processed"
        processed.mkdir()
        self.out = d / "annotated"

        write_jsonl(processed / "corpus.jsonl",
                    [{"id": u, "tokens": t} for u, t in zip(UIDS, TOKENS)])
        (splits / "split_v1.json").write_text(json.dumps({"test": [KT], "pool": []}), encoding="utf-8")
        (splits / "inception_manifest_v1.json").write_text(
            json.dumps({KT: UIDS}), encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def run_main(self, conll_text: str, fname: str = f"{KT}.conll") -> None:
        (self.exports / fname).write_text(conll_text, encoding="utf-8")
        sys.argv = ["import_annotations.py", "--exports", str(self.exports),
                    "--manifest", str(next(Path(self.tmp.name, "splits").glob("inception_manifest_*.json"))),
                    "--split", str(Path(self.tmp.name, "splits", "split_v1.json")),
                    "--corpus", str(Path(self.tmp.name, "processed", "corpus.jsonl")),
                    "--out", str(self.out)]
        ia.main()

    def read_out(self, part: str) -> list[dict]:
        return [json.loads(l) for l in (self.out / f"{part}.jsonl").open(encoding="utf-8")]

    def test_happy_path(self):
        self.run_main("Aspirin\tB-ILAC\nağrı\tB-HASTALIK\niçin\tO\n\n"
                      "Günde\tO\n1\tB-DOZ\ntablet\tI-DOZ\n")
        rows = self.read_out("test")
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["tags"], ["B-ILAC", "B-HASTALIK", "O"])
        self.assertEqual(rows[1]["tags"], ["O", "B-DOZ", "I-DOZ"])
        self.assertEqual(rows[0]["tokens"], TOKENS[0])

    def test_space_separated_conll2002(self):
        # INCEpTION CoNLL 2002 dışa aktarımı alanları tek boşlukla ayırır
        self.run_main("Aspirin B-ILAC\nağrı B-HASTALIK\niçin O\n\n"
                      "Günde O\n1 B-DOZ\ntablet I-DOZ\n")
        rows = self.read_out("test")
        self.assertEqual(rows[0]["tags"], ["B-ILAC", "B-HASTALIK", "O"])
        self.assertEqual(rows[1]["tags"], ["O", "B-DOZ", "I-DOZ"])

    def test_hash_token_space_format(self):
        # Korpustaki yalın "#" token'ı "# O" satırı olarak gelir, yorum sayılmaz
        write_jsonl(Path(self.tmp.name, "processed", "corpus.jsonl"),
                    [{"id": UIDS[0], "tokens": ["Aspirin", "#", "için"]},
                     {"id": UIDS[1], "tokens": TOKENS[1]}])
        self.run_main("Aspirin B-ILAC\n# O\niçin O\n\n"
                      "Günde O\n1 B-DOZ\ntablet I-DOZ\n")
        rows = self.read_out("test")
        self.assertEqual(rows[0]["tokens"][1], "#")
        self.assertEqual(rows[0]["tags"][1], "O")

    def test_comments_and_bare_type_repair(self):
        # "#" yorum satırları atlanır; öneksiz tür adı B-'ye, hatalı I- onarılır
        self.run_main("# text = birim\nAspirin\tILAC\nağrı\tI-HASTALIK\niçin\tO\n\n"
                      "Günde\tO\n1\tI-DOZ\ntablet\tI-DOZ\n")
        rows = self.read_out("test")
        self.assertEqual(rows[0]["tags"], ["B-ILAC", "B-HASTALIK", "O"])
        self.assertEqual(rows[1]["tags"], ["O", "B-DOZ", "I-DOZ"])

    def test_token_mismatch_fails(self):
        with self.assertRaises(SystemExit):
            self.run_main("Aspirin\tB-ILAC\nfarklı\tO\niçin\tO\n\n"
                          "Günde\tO\n1\tB-DOZ\ntablet\tI-DOZ\n")

    def test_block_count_mismatch_fails(self):
        with self.assertRaises(SystemExit):
            self.run_main("Aspirin\tB-ILAC\nağrı\tO\niçin\tO\n")

    def test_unknown_tag_fails(self):
        with self.assertRaises(SystemExit):
            self.run_main("Aspirin\tB-ILAC\nağrı\tB-RENK\niçin\tO\n\n"
                          "Günde\tO\n1\tB-DOZ\ntablet\tI-DOZ\n")

    def test_missing_export_warns(self):
        # İkinci bir KT manifest'te ama dosyası yok -> uyarı, test yine de yazar
        manifest_p = next(Path(self.tmp.name, "splits").glob("inception_manifest_*.json"))
        m = json.loads(manifest_p.read_text(encoding="utf-8"))
        m["KT8888"] = ["KT8888-s1-cc"]
        manifest_p.write_text(json.dumps(m), encoding="utf-8")
        split_p = Path(self.tmp.name, "splits", "split_v1.json")
        s = json.loads(split_p.read_text(encoding="utf-8"))
        s["pool"] = ["KT8888"]
        split_p.write_text(json.dumps(s), encoding="utf-8")
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            self.run_main("Aspirin\tB-ILAC\nağrı\tO\niçin\tO\n\n"
                          "Günde\tO\n1\tB-DOZ\ntablet\tI-DOZ\n")
        self.assertIn("KT8888", err.getvalue())
        self.assertEqual(len(self.read_out("test")), 2)

    def test_skip_units_are_dropped(self):
        # skip_units.json'daki birim dosyada durur (blok sırası korunur) ama çıktıya girmez
        Path(self.tmp.name, "splits", "skip_units.json").write_text(
            json.dumps({"units": {UIDS[1]: "e-imza altbilgisi"}}), encoding="utf-8")
        self.run_main("Aspirin\tB-ILAC\nağrı\tO\niçin\tO\n\n"
                      "Günde\tO\n1\tO\ntablet\tO\n")
        rows = self.read_out("test")
        self.assertEqual([r["id"] for r in rows], [UIDS[0]])


if __name__ == "__main__":
    unittest.main()

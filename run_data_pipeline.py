"""Veri hattını baştan sona çalıştırır. Kullanım:  python run_data_pipeline.py [--from ADIM]

Adımlar: catalog -> select -> download -> extract -> corpus -> split -> sample -> inception -> tlner
`split` adımı, dondurulmuş bölme dosyası varsa üzerine yazmaz ve atlanır.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

SRC = Path(__file__).parent / "src" / "data"
STEPS = [
    ("catalog", "fetch_catalog.py"),
    ("select", "select_drugs.py"),
    ("download", "download_kt.py"),
    ("extract", "extract_text.py"),
    ("corpus", "build_corpus.py"),
    ("split", "make_split.py"),
    ("sample", "sample_units.py"),
    ("inception", "export_inception.py"),
    ("tlner", "fetch_tlner.py"),
]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--from", dest="start", default="catalog", choices=[s for s, _ in STEPS])
    a = ap.parse_args()
    names = [s for s, _ in STEPS]
    for name, script in STEPS[names.index(a.start):]:
        if name == "split" and list((Path(__file__).parent / "data" / "splits").glob("split_*.json")):
            print("== split: dondurulmuş bölme var, atlandı")
            continue
        print(f"== {name}")
        subprocess.run([sys.executable, script], cwd=SRC, check=True)


if __name__ == "__main__":
    main()

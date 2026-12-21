"""KT PDF'lerinden metin çıkarır: data/raw/kt/*.pdf -> data/interim/text/*.txt (git dışı).

Önce `pdftotext` (poppler) denenir, yoksa `pypdf` kullanılır. Metin katmanı olmayan
(taranmış) PDF'ler `extract_report.csv` içinde işaretlenir.
"""
from __future__ import annotations

import csv
import shutil
import subprocess

from common import DATA, RAW_KT, TEXT_DIR

MIN_CHARS = 1500  # bundan kısa metin büyük olasılıkla taranmış / bozuk PDF


def pdftotext(pdf, out) -> bool:
    exe = shutil.which("pdftotext")
    if not exe:
        return False
    subprocess.run([exe, "-enc", "UTF-8", str(pdf), str(out)], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return True


def pypdf_text(pdf, out) -> None:
    from pypdf import PdfReader
    r = PdfReader(str(pdf))
    out.write_text("\n".join((p.extract_text() or "") for p in r.pages), encoding="utf-8")


def main() -> None:
    TEXT_DIR.mkdir(parents=True, exist_ok=True)
    rows = []
    for pdf in sorted(RAW_KT.glob("*.pdf")):
        out = TEXT_DIR / f"{pdf.stem}.txt"
        tool = "pdftotext"
        try:
            if not pdftotext(pdf, out):
                tool = "pypdf"
                pypdf_text(pdf, out)
            n = len(out.read_text(encoding="utf-8", errors="replace"))
            status = "ok" if n >= MIN_CHARS else "short"
        except Exception as e:  # noqa: BLE001
            n, status = 0, f"error: {e}"
        rows.append({"kt_id": pdf.stem, "tool": tool, "chars": n, "status": status})
    rep = DATA / "interim" / "extract_report.csv"
    with rep.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["kt_id", "tool", "chars", "status"])
        w.writeheader()
        w.writerows(rows)
    bad = [r for r in rows if r["status"] != "ok"]
    print(f"{len(rows)} PDF işlendi, sorunlu: {len(bad)} -> {rep}")
    for r in bad:
        print("  ", r)


if __name__ == "__main__":
    main()

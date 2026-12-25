"""paper/draft_en.md -> paper/draft_en.pdf (markdown-it ile HTML, Edge ya da Chrome ile PDF).

  python paper/build_pdf.py

Baştaki `> **Draft` notu PDF'e girmez; kalan `[AUTHORS]` / `[LLM]` işaretleri ekrana yazılır.
"""
from __future__ import annotations

import re
import subprocess
import sys
import tempfile
from pathlib import Path

from markdown_it import MarkdownIt

HERE = Path(__file__).resolve().parent
BROWSERS = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Google\Chrome\Application\chrome.exe"]
CSS = """
@page { size: A4; margin: 22mm 20mm 20mm; @bottom-center { content: counter(page); font: 9pt "Times New Roman", serif; } }
body { font: 10.5pt/1.38 "Times New Roman", Cambria, serif; color: #000; text-align: justify; hyphens: auto; }
h1 { font-size: 17pt; text-align: center; line-height: 1.2; margin: 0 0 8pt; }
h1 + p { text-align: center; margin: 0 0 14pt; }
h2 { font-size: 12.5pt; margin: 14pt 0 4pt; } h3 { font-size: 11pt; margin: 10pt 0 3pt; }
h2, h3 { break-after: avoid; text-align: left; }
p { margin: 0 0 6pt; orphans: 3; widows: 3; } ul, ol { margin: 0 0 6pt; padding-left: 18pt; } li { margin-bottom: 2pt; }
code { font: 0.86em Consolas, monospace; }
table { border-collapse: collapse; margin: 4pt auto 10pt; font-size: 8.5pt; border-top: 1pt solid #000; border-bottom: 1pt solid #000; }
th { border-bottom: 0.6pt solid #000; text-align: left; } td, th { padding: 2pt 4pt; vertical-align: top; }
table { text-align: left; hyphens: none; white-space: nowrap; } tr, table, figure, img { break-inside: avoid; }
p.caption { text-align: left; font-size: 9.5pt; break-after: avoid; margin: 8pt 0 2pt; }
p.figure { text-align: center; margin: 8pt 0 2pt; break-after: avoid; } p.figure img { width: 125mm; }
.refs li { font-size: 9pt; text-align: left; overflow-wrap: anywhere; }
"""


def to_html(md: str) -> str:
    md = re.sub(r"^> \*\*Draft.*?\n\n", "", md, flags=re.M | re.S)
    body = MarkdownIt("commonmark").enable("table").render(md)
    body = body.replace("<p><strong>Table ", '<p class="caption"><strong>Table ')
    body = body.replace("<p><strong>Figure ", '<p class="caption after"><strong>Figure ')
    body = re.sub(r"<p>(<img [^>]*>)</p>", r'<p class="figure">\1</p>', body)
    head, sep, refs = body.partition("<h2>References</h2>")
    body = head + sep + f'<div class="refs">{refs}</div>'
    return f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>TrProspNER</title><style>{CSS}</style></head><body>{body}</body></html>'


def main() -> None:
    md = (HERE / "draft_en.md").read_text(encoding="utf-8")
    left = [f"{i}: {l[:90]}" for i, l in enumerate(md.splitlines(), 1) if re.search(r"\[(LLM|AUTHORS)\]", l) and not l.startswith(">")]
    print("açık işaretler:", *(left or ["yok"]), sep="\n  ")
    browser = next((b for b in BROWSERS if Path(b).exists()), None) or sys.exit("Edge ya da Chrome bulunamadı")
    html, out = HERE / "_draft.html", HERE / "draft_en.pdf"
    html.write_text(to_html(md), encoding="utf-8")
    try:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as prof:
            subprocess.run([browser, "--headless=new", "--disable-gpu", f"--user-data-dir={prof}", "--no-pdf-header-footer",
                            f"--print-to-pdf={out}", html.as_uri()], check=True, capture_output=True, timeout=120)
    finally:
        html.unlink()
    print(f"-> {out} ({out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()

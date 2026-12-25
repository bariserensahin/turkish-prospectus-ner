"""Makaledeki öğrenme eğrisi (İngilizce etiketli): reports/results_prosp.csv -> reports/prosp/figure1_en.png.

  python src/eval/paper_figure.py

Örnekle eğitilen ya da örnek gören modeller çizgi (ortalama ± 1 std), örneksiz modeller kesikli yatay çizgi.
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from make_report import GRID, MUTED, ROOT, SERIES, TEXT, norm_k, summarize  # noqa: E402

KS = [0, 1, 5, 10, 20, "full"]
CURVES = {"bert-base-turkish-cased": "BERTurk", "xlm-roberta-base": "XLM-R", "qwen3-vl:4b-instruct": "Qwen3-VL 4B"}
FLAT = {"gliner_multi-v2.1-tr": "GLiNER, zero-shot", "dictionary": "Dictionary"}


def main() -> None:
    df = pd.read_csv(ROOT / "reports/results_prosp.csv")
    df = df[df["k"].astype(str) != "insan"].copy()
    df["k"] = df["k"].map(norm_k)
    s = summarize(df)
    fig, ax = plt.subplots(figsize=(6.6, 4.0), dpi=300)
    for (m, name), c, mark in zip(CURVES.items(), SERIES, "osD"):
        d = s[s["model"] == m]
        x = [KS.index(k) for k in d["k"]]
        ax.fill_between(x, d["mean"] - d["std"], d["mean"] + d["std"], color=c, alpha=0.15, lw=0)
        ax.plot(x, d["mean"], color=c, lw=2, marker=mark, ms=6, label=name, markeredgecolor="white", markeredgewidth=1)
        ax.annotate(f"{d['mean'].iloc[-1]:.2f}", (x[-1], d["mean"].iloc[-1]), xytext=(0, 9) if name.startswith("Qwen") else (8, 5 if name == "BERTurk" else -5),
                    textcoords="offset points", va="center",
                    ha="center" if name.startswith("Qwen") else "left", fontsize=8, color=TEXT)
    for (m, name), ls in zip(FLAT.items(), ("--", ":")):
        v = s[s["model"] == m]["mean"].iloc[0]
        ax.axhline(v, color=MUTED, lw=1.3, ls=ls, label=name, zorder=1)
    ax.set_xticks(range(len(KS)), [str(k) for k in KS])
    ax.set_xlim(-0.2, len(KS) - 0.5)
    ax.set_ylim(0, 0.85)
    ax.set_xlabel("Examples per entity type (K)", color=TEXT, fontsize=9)
    ax.set_ylabel("Strict span micro F1", color=TEXT, fontsize=9)
    ax.grid(axis="y", color=GRID, lw=0.8)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color(GRID)
    ax.tick_params(colors=MUTED, labelsize=8)
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    fig.tight_layout()
    fig.savefig(ROOT / "reports/prosp/figure1_en.png")


if __name__ == "__main__":
    main()

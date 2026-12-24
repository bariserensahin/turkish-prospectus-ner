"""Sonuç tablosu ve çizimler: reports/results_<veri>.csv -> reports/<veri>/.

Örnek:
  python src/eval/collect.py --data tlner
  python src/eval/make_report.py --data tlner

Üretilenler:
  * learning_curve.png: K'ya karşı katı mikro F1 (model başına ortalama ve ±1 std bandı). K ekseni
    sıralı ve eşit aralıklı (0, 1, 5, 10, 20, 50, 100, tam); log ölçekle aynı sıra, ama K=0 ve "tam" da sığar.
  * per_type_<model>.png: tür x K ısı haritası (tek renk tonu, açık -> koyu = düşük -> yüksek F1).
  * summary.md: model x K tablosu (ortalama ± std, koşu sayısı) ve kesişme K'si.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
K_ORDER = [0, 1, 5, 10, 20, 50, 100, "full"]
K_LABEL = {k: ("tam" if k == "full" else str(k)) for k in K_ORDER}
# Kategorik renkler sabit sırayla atanır (dataviz varsayılan paleti, açık zemin)
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
SEQ = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
TEXT, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"


def norm_k(k):
    return "full" if str(k) == "full" else int(float(k))


def summarize(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby(["model", "k"])
    s = pd.DataFrame({"mean": g["micro_f1"].mean(), "std": g["micro_f1"].std(ddof=1).fillna(0),
                      "n": g.size(), "n_test": g["n_test"].min()}).reset_index()
    s["kpos"] = s["k"].map(K_ORDER.index)
    return s.sort_values(["model", "kpos"])


def plot_curve(s: pd.DataFrame, data: str, out: Path) -> None:
    fig, ax = plt.subplots(figsize=(8, 4.8), dpi=150)
    models = sorted(s["model"].unique())
    full_test = s["n_test"].max()
    ends = []
    for i, m in enumerate(models):
        c = SERIES[i % len(SERIES)]
        d = s[s["model"] == m]
        ax.fill_between(d["kpos"], d["mean"] - d["std"], d["mean"] + d["std"], color=c, alpha=0.15, lw=0)
        part = d["n_test"].min() < full_test
        label = f"{m} (test: {int(d['n_test'].min())} cümle)" if part else m
        ax.plot(d["kpos"], d["mean"], color=c, lw=2, marker="o", ms=5, label=label,
                markeredgecolor="white", markeredgewidth=1.5)
        last = d.iloc[-1]
        ends.append([last["kpos"], last["mean"], last["mean"]])
    # Aynı K'da biten eğrilerin değer etiketleri üst üste binmesin: dikeyde en az 0,04 aralık
    for kpos in {e[0] for e in ends}:
        grp = sorted((e for e in ends if e[0] == kpos), key=lambda e: e[1])
        for lo, hi in zip(grp, grp[1:]):
            hi[2] = max(hi[2], lo[2] + 0.04)
    for kpos, y, ylab in ends:
        ax.annotate(f"{y:.2f}", (kpos, y), xytext=(kpos + 0.12, ylab), textcoords="data",
                    va="center", fontsize=8, color=TEXT)
    ax.set_xticks(range(len(K_ORDER)), [K_LABEL[k] for k in K_ORDER])
    ax.set_xlim(-0.3, len(K_ORDER) - 0.4)
    ax.set_ylim(0, 1)
    ax.set_xlabel("Tür başına eğitim örneği (K)", color=MUTED)
    ax.set_ylabel("Katı span mikro F1", color=MUTED)
    ax.set_title(f"{data.upper()}: az veriyle öğrenme eğrisi (ortalama ± 1 std, 5 tohum)", color=TEXT,
                 fontsize=11, loc="left")
    ax.grid(axis="y", color=GRID, lw=0.8)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color(GRID)
    ax.tick_params(colors=MUTED)
    if len(models) > 1:
        ax.legend(frameon=False, fontsize=8, loc="lower right")
    fig.tight_layout()
    fig.savefig(out)
    plt.close(fig)


def plot_types(df: pd.DataFrame, model: str, out: Path) -> None:
    cols = [c for c in df.columns if c.startswith("f1_")]
    d = df[df["model"] == model].groupby("k")[cols].mean()
    d = d.reindex([k for k in K_ORDER if k in d.index])
    from matplotlib.colors import LinearSegmentedColormap
    cmap = LinearSegmentedColormap.from_list("seq", SEQ)
    fig, ax = plt.subplots(figsize=(1.2 + 0.7 * len(d), 0.6 + 0.45 * len(cols)), dpi=150)
    im = ax.imshow(d.T.values, cmap=cmap, vmin=0, vmax=1, aspect="auto")
    ax.set_xticks(range(len(d)), [K_LABEL[k] for k in d.index])
    ax.set_yticks(range(len(cols)), [c[3:] for c in cols])
    for (j, i), v in pd.DataFrame(d.T.values).stack().items():
        ax.text(i, j, f"{v:.2f}", ha="center", va="center", fontsize=7, color="white" if v > 0.55 else TEXT)
    ax.set_xlabel("K", color=MUTED)
    ax.set_title(f"{model}: tür bazında F1", fontsize=10, loc="left", color=TEXT)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.tick_params(colors=MUTED, length=0)
    fig.colorbar(im, ax=ax, fraction=0.04, pad=0.02).outline.set_visible(False)
    fig.tight_layout()
    fig.savefig(out)
    plt.close(fig)


def crossing_k(s: pd.DataFrame, a: str, b: str):
    """a'nın b'yi ortalamada ilk geçtiği K (b'nin o K'da sonucu yoksa b'nin en iyi sonucuyla kıyaslanır)."""
    best_b = s[s["model"] == b]["mean"].max()
    for k in K_ORDER:
        ra = s[(s["model"] == a) & (s["k"] == k)]
        rb = s[(s["model"] == b) & (s["k"] == k)]
        if ra.empty:
            continue
        ref = rb["mean"].iloc[0] if not rb.empty else best_b
        if ra["mean"].iloc[0] > ref:
            return K_LABEL[k]
    return "yok"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="tlner")
    a = ap.parse_args()
    df = pd.read_csv(ROOT / "reports" / f"results_{a.data}.csv")
    df = df[df["k"].astype(str) != "insan"].copy()  # kontrol koşusu; first_labels.py tablosunda
    df["k"] = df["k"].map(norm_k)
    if a.data == "prosp":  # havuz K = 50 ve 100'e yetmiyor
        K_ORDER[:] = [k for k in K_ORDER if k not in (50, 100)]
    out = ROOT / "reports" / a.data
    out.mkdir(parents=True, exist_ok=True)
    s = summarize(df)
    plot_curve(s, a.data, out / "learning_curve.png")
    for m in df[df["family"] == "encoder"]["model"].unique():
        plot_types(df, m, out / f"per_type_{m}.png")

    lines = [f"# {a.data.upper()} sonuçları", "", "Katı span mikro F1, ortalama ± std (koşu sayısı).", "",
             "| Model | " + " | ".join(K_LABEL[k] for k in K_ORDER) + " |",
             "| --- |" + " --- |" * len(K_ORDER)]
    full_test = int(df["n_test"].max())
    for m in sorted(s["model"].unique()):
        cells = []
        for k in K_ORDER:
            r = s[(s["model"] == m) & (s["k"] == k)]
            mark = " †" if not r.empty and r["n_test"].iloc[0] < full_test else ""
            cells.append("" if r.empty else f"{r['mean'].iloc[0]:.3f} ± {r['std'].iloc[0]:.3f} ({r['n'].iloc[0]}){mark}")
        lines.append(f"| {m} | " + " | ".join(cells) + " |")
    if (s["n_test"] < full_test).any():
        lines += ["", f"† Test setinin yalnız bir kısmında (ilk {int(s['n_test'].min())} / {full_test} cümle) "
                  "koşturuldu; diğer satırlarla doğrudan karşılaştırma için significance.py ortak cümleleri kullanır."]
    enc = sorted(df[df["family"] == "encoder"]["model"].unique())
    other = sorted(df[df["family"] != "encoder"]["model"].unique())
    if enc and other:
        lines += ["", "## Kesişme K'si", "", "Encoder'ın diğer modeli ortalamada ilk geçtiği K "
                  "(diğer modelin o K'da sonucu yoksa en iyi sonucuyla kıyaslanır).", "",
                  "| Encoder | Diğer model | Kesişme K'si |", "| --- | --- | --- |"]
        lines += [f"| {e} | {o} | {crossing_k(s, e, o)} |" for e in enc for o in other]
    (out / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"rapor -> {out}")


if __name__ == "__main__":
    main()

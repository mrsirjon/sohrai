"""Draw the README figures from the numbers in results/benchmark (Dec 2026 run).

    python scripts/make_figures.py      # writes docs/figures/*.png
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

OUT = Path(__file__).resolve().parents[1] / "docs" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

BLUE, ORANGE = "#257de0", "#f47230"          # validated pair (CVD-safe)
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": INK2, "axes.labelcolor": INK,
    "xtick.color": INK2, "ytick.color": INK, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True,
    "legend.frameon": False, "figure.dpi": 100, "savefig.dpi": 200, "savefig.bbox": "tight",
})


def save(fig, name):
    fig.savefig(OUT / name, facecolor="white")
    plt.close(fig)


def dotplot(rows, title, name, xmax=40):
    """rows: (label, ours, (test, lo, hi), (valid, lo, hi)); sorted top = best on test."""
    fig, ax = plt.subplots(figsize=(7.2, 0.52 * len(rows) + 1.3))
    for i, (lab, ours, t, v) in enumerate(rows):
        y = len(rows) - 1 - i
        for (m, lo, hi), dy, c in ((t, 0.13, BLUE), (v, -0.13, ORANGE)):
            ax.plot([lo, hi], [y + dy] * 2, color=c, lw=2, solid_capstyle="round")
            ax.plot(m, y + dy, "o", color=c, ms=7, mec="white", mew=1.5)
        ax.text(t[2] + 0.6, y + 0.13, f"{t[0]:.1f}", va="center", fontsize=8.5, color=INK2)
        ax.text(v[2] + 0.6, y - 0.13, f"{v[0]:.1f}", va="center", fontsize=8.5, color=INK2)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows][::-1])
    for tl, r in zip(ax.get_yticklabels(), rows[::-1]):
        if r[1]:
            tl.set_fontweight("bold")
    ax.set_xlim(15, xmax)
    ax.set_xlabel("Word error rate, % (lower is better) — dot = WER, line = 95 % speaker-bootstrap interval")
    ax.grid(axis="y", visible=False)
    ax.legend(handles=[Line2D([], [], color=BLUE, marker="o", lw=2, label="test (30 unseen speakers)"),
                       Line2D([], [], color=ORANGE, marker="o", lw=2, label="valid_seen (official validation)")],
              loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2, fontsize=8.5)
    ax.set_title(title, loc="left", fontsize=11.5, fontweight="bold", color=INK, pad=26)
    save(fig, name)


dotplot([("IndicConformer 600M", False, (22.8, 21.1, 24.6), (28.0, 26.5, 29.5)),
         ("SraVaani-1.0", False, (25.4, 23.0, 27.9), (30.3, 28.7, 32.0)),
         ("Whisper large-v3 (ours)", True, (27.8, 25.2, 30.5), (29.9, 28.3, 31.6)),
         ("Whisper small v3 (ours)", True, (30.6, 27.6, 33.9), (32.8, 30.9, 34.6)),
         ("Whisper small v2 (ours)", True, (30.9, 27.9, 34.1), (33.2, 31.4, 35.1))],
        "Santali ASR, full evaluation sets", "benchmark_full.png")

dotplot([("IndicConformer 600M", False, (22.9, 20.8, 25.0), (25.4, 23.4, 27.6)),
         ("SraVaani-1.0", False, (24.4, 21.7, 27.6), (26.7, 24.7, 28.9)),
         ("Bodhan Indic-Transcribe", False, (25.5, 23.1, 28.4), (27.3, 25.3, 29.5)),
         ("Whisper large-v3 (ours)", True, (26.4, 23.7, 29.6), (28.1, 26.0, 30.2)),
         ("Whisper small v3 (ours)", True, (29.4, 26.3, 33.4), (29.8, 27.7, 31.9)),
         ("Whisper small v2 (ours)", True, (29.7, 26.5, 33.6), (30.2, 28.0, 32.5)),
         ("Shruti", False, (31.2, 28.0, 34.9), (38.5, 36.3, 41.0))],
        "All seven systems on a shared subset (500 test / 451 valid_seen clips)", "benchmark_7systems.png", xmax=44)

# --- WER by speaking style, ours vs IndicConformer (test) ---
styles = ["Read", "Extempore", "Conversation"]
ours, ic = [21.7, 26.3, 37.9], [18.4, 21.8, 29.7]
fig, ax = plt.subplots(figsize=(6.4, 3.4))
x = range(len(styles)); w = 0.36
b1 = ax.bar([i - w / 2 - 0.01 for i in x], ours, w, color=BLUE, label="Whisper large-v3 (ours)")
b2 = ax.bar([i + w / 2 + 0.01 for i in x], ic, w, color=ORANGE, label="IndicConformer 600M")
for bars in (b1, b2):
    for b in bars:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.6, f"{b.get_height():.1f}",
                ha="center", fontsize=8.5, color=INK2)
for i, (a, b) in enumerate(zip(ours, ic)):
    ax.text(i, max(a, b) + 3.2, f"{a - b:.1f} behind", ha="center", fontsize=9, color=INK, fontweight="bold")
ax.set_xticks(list(x)); ax.set_xticklabels(styles)
ax.set_ylim(0, 46); ax.set_ylabel("WER, % (test)"); ax.grid(axis="x", visible=False)
ax.legend(loc="upper left", fontsize=8.5)
ax.set_title("The gap grows on conversational speech", loc="left", fontsize=11.5, fontweight="bold", color=INK)
save(fig, "wer_by_style.png")

# --- Tokens per character ---
labels = ["English", "Hindi", "Bengali", "Ol Chiki\n(native)", "Ol Chiki via\nLatin proxy"]
vals = [0.2, 1.4, 2.3, 2.99, 0.52]
fig, ax = plt.subplots(figsize=(6.4, 3.3))
bars = ax.bar(labels, vals, 0.55, color=[GRID, GRID, GRID, BLUE, BLUE], edgecolor=[INK2, INK2, INK2, BLUE, BLUE], linewidth=0.8)
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.06, f"{v:.2f}".rstrip("0").rstrip("."), ha="center", fontsize=9, color=INK)
ax.annotate("5.7x fewer tokens", xy=(4, 0.9), xytext=(3.45, 2.2), fontsize=9.5, fontweight="bold", color=INK,
            arrowprops=dict(arrowstyle="->", color=INK2, lw=1))
ax.set_ylim(0, 3.5); ax.set_ylabel("Whisper tokens per character"); ax.grid(axis="x", visible=False)
ax.set_title("Whisper's tokenizer has no Ol Chiki", loc="left", fontsize=11.5, fontweight="bold", color=INK)
ax.text(0, -0.28, "English, Hindi, Bengali: sample sentences. Ol Chiki and proxy: 20,000 training transcripts.",
        transform=ax.transAxes, fontsize=7.8, color=INK2)
save(fig, "tokens_per_char.png")

# --- E8 dev WER curves ---
steps = [1000, 2000, 3000, 4000, 5000, 5856]
native = [42.37, 37.96, 35.63, 34.74, 34.06, 33.58]
proxy_steps, proxy = [1000, 2000, 3000, 4000, 5000], [41.38, 39.65, 33.94, 34.63, 32.88]
fig, ax = plt.subplots(figsize=(6.4, 3.4))
ax.plot(steps, native, color=ORANGE, lw=2, marker="o", ms=5, mec="white", label="E8a: native Ol Chiki labels")
ax.plot(proxy_steps, proxy, color=BLUE, lw=2, marker="o", ms=5, mec="white", label="E8b: Latin proxy labels")
ax.text(steps[-1] + 80, native[-1], "native", va="center", fontsize=9, color=INK)
ax.text(proxy_steps[-1] + 80, proxy[-1] - 0.4, "proxy", va="center", fontsize=9, color=INK)
ax.set_xlim(700, 6400); ax.set_ylim(31, 44)
ax.set_xlabel("Training step (Whisper small, 2 epochs)"); ax.set_ylabel("Dev WER, % (scored in Ol Chiki)")
ax.legend(loc="upper right", fontsize=8.5)
ax.set_title("E8: the proxy run is ahead at 4 of 5 checkpoints", loc="left", fontsize=11.5, fontweight="bold", color=INK)
save(fig, "e8_dev_curve.png")
print("wrote", sorted(p.name for p in OUT.glob("*.png")))

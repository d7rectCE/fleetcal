"""Rebuild the report graphic from the two fixed cohorts."""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

root = Path(__file__).resolve().parent
s = json.loads((root / "results/summary.json").read_text("utf8"))
target = root / "report"
target.mkdir(exist_ok=True)
fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
for ax, (year, part) in zip(axes, s["years"].items(), strict=True):
    keys = ["fifo", "score", "scaled", "rank"]
    vals = [part["rules"][m]["hits"] for m in keys]
    ax.barh(np.arange(4), vals, height=0.52, color=["#72869a", "#48637b", "#07786e", "#9e5020"])
    for j, v in enumerate(vals):
        ax.text(v + 0.45, j, f"{v:.2f}".rstrip("0").rstrip(".").replace(".", ","), va="center", fontsize=11)
    ax.set_xlim(0, 28)
    ax.set_ylim(3.6, -0.6)
    ax.set_title(f"{year}   ·   {part['used']} разборов", fontsize=12)
    ax.set_yticks(range(4), ["Порядок поступления", "Скор PH", "Скор / разброс", "Ранг по опоре"])
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=7)
    ax.set_xticks([])
fig.suptitle("Сколько раз выбранная турбина была в журнале остановов", fontsize=15, fontweight="bold", y=0.96)
fig.text(
    0.03,
    0.04,
    "Один выбор на непустой блок из двух суток. При равенстве учитывается среднее по возможным вариантам.",
    fontsize=10,
)
fig.subplots_adjust(left=0.212, top=0.75, bottom=0.13, right=0.98, wspace=0.1)
fig.savefig(target / "comparison.png", dpi=145)

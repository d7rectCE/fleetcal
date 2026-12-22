"""Render a compact Russian summary from the registered comparisons."""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

root = Path(__file__).resolve().parent
dest = root / "report"
dest.mkdir(exist_ok=True)
data = json.loads((root / "results/summary.json").read_text("utf-8"))["series"]
methods = ["local", "joint30", "joint120", "known"]
cases = ["step", "ramp", "variance", "ar", "before"]
names = ["Скачок среднего", "Плавный рост", "Разброс инноваций ×2", "Корреляция 0,70 → 0,95", "Сдвиг до запуска"]
overview = {}
for seed, series in data.items():
    overview[seed] = {}
    for name, x in series.items():
        rec = {"paths": x["attempts"], "flags": x["flags"]}
        if name != "null":
            rec["auc_ph"] = x["test"]["auc_score"]
        for m in methods:
            method = x["methods"][m]
            rec[m] = {"p_le_0.05": method["levels"]["20"], "p_le_0.0005": method["levels"]["2000"]}
            if name != "null":
                rec[m].update(x["test"]["methods"][m])
        overview[seed][name] = rec
(dest / "overview.json").write_bytes((json.dumps(overview, indent=2, ensure_ascii=False) + "\n").encode())
fig, axes = plt.subplots(1, 2, figsize=(11, 5), sharey=True)
colors = ["#153655", "#c45419", "#587d33", "#6550a3", "#008782"]
for ax, (seed, series) in zip(axes, overview.items(), strict=True):
    ax.axvline(0.5, color="#64748b", lw=1, ls="--")
    for i, label in enumerate(["PH", "Локальный", "Опора 30", "Опора 120", "Известный закон"]):
        vals = [series[c]["auc_ph"] if i == 0 else series[c][methods[i - 1]]["auc"] for c in cases]
        ax.scatter(
            vals,
            np.arange(5) + (i - 2) * 0.125,
            color=colors[i],
            s=34,
            label=label,
            edgecolor="white",
            linewidth=0.4,
            zorder=3,
        )
    ax.set_title(f"Серия {seed}", fontsize=11)
    ax.set_xlim(0.45, 0.85)
    ax.set_xticks([0.5, 0.6, 0.7, 0.8], ["0,50", "0,60", "0,70", "0,80"])
    ax.set_yticks(range(5), names)
    ax.set_ylim(4.55, -0.55)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=7)
    ax.grid(axis="x", alpha=0.2)
    for y in [0.5, 1.5, 2.5, 3.5]:
        ax.axhline(y, color="#e4e9ef", lw=0.8)
fig.suptitle("Различимость изменений среди предупреждений Page–Hinkley", fontsize=15, fontweight="bold", y=0.96)
fig.text(
    0.5,
    0.885,
    "AUC на отложенных флагах по скору PH или по убыванию значимости (−p). Пунктир соответствует случайному порядку.",
    ha="center",
    fontsize=10,
)
fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center", ncol=5, frameon=False, bbox_to_anchor=(0.5, 0.015))
fig.subplots_adjust(left=0.235, right=0.98, bottom=0.18, top=0.78, wspace=0.08)
fig.savefig(dest / "comparison.png", dpi=150)

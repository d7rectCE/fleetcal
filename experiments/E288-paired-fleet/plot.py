"""Draw from the stored park-level interval estimates."""

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

base = Path(__file__).resolve().parent
with (base / "results/summary.csv").open(encoding="utf-8") as f:
    rows = {(r["case"], r["method"]): r for r in csv.DictReader(f) if r["seed"] == "both"}
names = {
    "E260": "E260",
    "local_match": "Без соседей",
    "noflag_match": "Без условия флага",
    "edBonf_match": "e-d-Bonferroni",
    "graph_match": "Граф Spertus",
    "edBH_match": "e-d-BH",
    "Bonf_match": "Бонферрони",
    "BH_match": "BH",
}
ink = "#192e46"
fig, axes = plt.subplots(1, 2, figsize=(11.5, 5.1))
fig.subplots_adjust(left=0.195, right=0.95, top=0.75, bottom=0.17, wspace=0.31)
fig.text(0.035, 0.91, "Что происходит, когда меняются 10 соседних моделей", fontsize=18, weight="bold", color=ink)
fig.text(
    0.035,
    0.84,
    "3 000 парков по 100 моделей  •  единая дата сдвига  •  пороги выровнены на исправном парке A",
    fontsize=11,
    color="#425976",
)
for j, (field, title, lim, scale) in enumerate(
    [("hit", "Найдены за 192 факта, %", (0, 104), 100), ("EV", "Ложных заявок за 720 фактов", (0, 0.39), 1)]
):
    ax = axes[j]
    ax.set_title(title, loc="left", size=12, weight="bold", color=ink, pad=10)
    for y, key in enumerate(names):
        z = rows["chain", key]
        val, lo, hi = [float(z[field + s]) * scale for s in ("", "_lo", "_hi")]
        color = "#bd4c33" if float(z["EV_lo"]) > 0.05 else "#007d73" if key == "E260" else "#506d92"
        ax.hlines(y, 0, val, color=color, alpha=0.27, lw=5)
        ax.errorbar(val, y, xerr=[[val - lo], [hi - val]], fmt="o", ms=6, capsize=3, color=color)
        ax.text(
            hi + 0.023 * lim[1],
            y,
            format(val, ".1f" if not j else ".3f").replace(".", ","),
            va="center",
            color=color,
            size=10,
            weight="bold",
        )
    ax.set_xlim(lim)
    ax.set_ylim(len(names) - 0.5, -0.5)
    ax.set_yticks(range(len(names)), list(names.values()) if not j else [])
    ax.spines[:].set_visible(False)
    ax.grid(axis="x", color="#d9e3ed", lw=0.6)
    ax.set_axisbelow(True)
    ax.tick_params(length=0, pad=7, colors=ink)
    if j:
        ax.axvline(0.05, ls="--", color=ink, lw=1)
        ax.set_xticks([0, 0.05, 0.15, 0.25, 0.35], ["0", "0,05", "0,15", "0,25", "0,35"])
fig.text(
    0.035,
    0.036,
    "Отрезки у точек — 95% интервалы по паркам. Пунктир — лимит 0,05. Красным отмечено подтверждённое превышение.",
    color=ink,
    size=9.6,
)
(base / "report").mkdir(exist_ok=True)
fig.savefig(base / "report/chain.png", dpi=150)

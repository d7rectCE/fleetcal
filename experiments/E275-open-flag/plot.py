"""Plot archived confirmed counts, with separate denominators."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

here = Path(__file__).resolve().parent
s = json.loads((here / "results/summary.json").read_text("utf8"))
m = s["model"]["total"]
f = s["field"]["summaries"]["rank"]
fig, axes = plt.subplots(1, 2, figsize=(11.4, 3.8))
fig.subplots_adjust(left=0.18, right=0.94, wspace=0.75, top=0.74, bottom=0.21)
fig.suptitle("Ожидание вернуло часть находок на модели, но не на NYISO", fontsize=15, fontweight="bold", y=0.96)
for ax, head, labels, values, n in [
    (
        axes[0],
        "E148  /  1000 путей",
        ["Текущий флаг", "После флага", "Без фильтра"],
        [m[k]["hits"] for k in ("current", "open", "free")],
        1000,
    ),
    (axes[1], "NYISO  /  9 окон", ["Одна зона", "Общий рост"], [len(f[k]["lag_h"]) for k in ("local", "shared")], 9),
]:
    ax.barh(labels, [n] * len(labels), color="#ebeff3", height=0.54)
    ax.barh(labels, values, color=["#62829d", "#00756b", "#9faebd"] if n == 1000 else "#00756b", height=0.54)
    for i, v in enumerate(values):
        ax.text(n * 1.03, i, f"{v} / {n}", va="center", fontsize=10)
    ax.set_xlim(0, 1.3 * n)
    ax.set_title(head, loc="left", fontweight="bold", pad=12)
    ax.invert_yaxis()
    ax.set_xticks([])
    ax.tick_params(axis="y", length=0, pad=8)
    for side in ax.spines.values():
        side.set_visible(False)
fig.text(
    0.05,
    0.07,
    "Слева — обнаружения после сдвига. Справа — новые заявки на копиях с удвоенной ошибкой. Оба режима дали один охват.",
    fontsize=9,
)
fig.savefig(here / "report/comparison.png", dpi=150)

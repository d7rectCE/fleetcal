"""Plot E124's quota comparison from the registered summary."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent


def main():
    data = json.loads((HERE.parent / "results/summary.json").read_text(encoding="utf8"))
    cell = data["Penmanshiel"]["three_hours"]
    x = np.arange(len(cell["minimum"]["feasible_local"]))
    fig, axis = plt.subplots(figsize=(8.6, 4.15), layout="constrained")
    for values, label, color, offset in (
        (cell["policies"]["equal"]["quota"], "Равные", "#687687", -0.25),
        (cell["policies"]["allocated"]["quota"], "Выбранные по 2021", "#8b4925", 0),
        ([row[0] for row in cell["minimum"]["feasible_local"]], "Минимум по 2023–2024", "#006484", 0.25),
    ):
        axis.bar(x + offset, values, width=0.23, color=color, label=label)
    axis.set(xticks=x, xticklabels=[f"WT{i}" for i in range(11, 16)], ylim=(0, 27), ylabel="Единицы по 1/1200")
    axis.set_title("Penmanshiel · Трёхчасовая сетка", loc="left")
    axis.legend(loc="upper left", fontsize=9)
    axis.spines[["top", "right"]].set_visible(False)
    fig.savefig(HERE / "comparison.png", dpi=165)
    plt.close(fig)


if __name__ == "__main__":
    main()

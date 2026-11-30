"""Plot the registered E123 entry-context comparisons."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent


def main():
    data = json.loads((HERE.parent / "results/summary.json").read_text(encoding="utf8"))
    previous = HERE.parent.parent / "E122-cross-period-memory" / "results/summary.json"
    base = json.loads(previous.read_text(encoding="utf8"))
    folds = ("through_2021", "through_2022")
    prior = base["scada"]["Penmanshiel"]["three_hours"]
    now = data["scada"]["Penmanshiel"]["schedules"]["three_hours"]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.2), layout="constrained")
    x = np.arange(len(folds))
    for name, label, color, offset in (
        ("carry", "Полный перенос", "#657182", -0.25),
        ("wind", "Ветер", "#006484", 0),
        ("status", "Статус", "#9d5236", 0.25),
    ):
        cells = [
            (prior if name == "carry" else now)[key]["policies"][name]["targets"]["forced"]["summary"] for key in folds
        ]
        counts = [cell["policies"]["check"]["primary"]["12"]["hits"] for cell in cells]
        rates = [count / cell["targets"] for count, cell in zip(counts, cells, strict=True)]
        axes[0].bar(x + offset, rates, width=0.22, color=color, label=label)
        for i, cell in enumerate(cells):
            axes[0].text(i + offset, rates[i] + 0.02, f"{counts[i]}/{cell['targets']}", ha="center", fontsize=9)
    axes[0].set(xticks=x, xticklabels=("2022", "2023–2024"), ylim=(0, 0.94))
    axes[0].set_yticks((0, 0.2, 0.4, 0.6, 0.8), ("0%", "20%", "40%", "60%", "80%"))
    axes[0].set_title("Penmanshiel · Находки к 12 ч", loc="left")
    axes[0].legend(loc="upper left", fontsize=8)
    metro = data["metropt"]["2022"]["minute"]
    full = sum(base["metropt"]["2022"]["minute"]["policies"]["carry"]["false"])
    fixed = full - sum(metro["fixed"]["lost_false_at_fixed_cutoff"])
    counts = (full, fixed, sum(metro["false"]))
    labels = ("Полный перенос", "Фильтр, старый порог", "Фильтр, новый порог")
    y = np.arange(len(labels))
    axes[1].barh(y, counts, height=0.52, color=("#657182", "#006484", "#006484"))
    for i, count in enumerate(counts):
        axes[1].text(count + 1, i, str(count), va="center", fontsize=9)
    axes[1].set(yticks=y, yticklabels=labels, xlim=(0, 62))
    axes[1].invert_yaxis()
    axes[1].set_title("MetroPT · Ложные адреса за 1592 ч", loc="left")
    for axis in axes:
        axis.spines[["top", "right"]].set_visible(False)
    fig.savefig(HERE / "comparison.png", dpi=165)
    plt.close(fig)


if __name__ == "__main__":
    main()

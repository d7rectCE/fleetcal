"""Compare the registered SCADA and MetroPT memory variants."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent


def main():
    data = json.loads((HERE.parent / "results/summary.json").read_text(encoding="utf8"))
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.4), layout="constrained")
    colors = ("#8b4925", "#006484")
    labels = ("Сброс памяти", "Память через границу")
    folds = data["scada"]["Penmanshiel"]["three_hours"]
    x = np.arange(len(folds))
    for name, color, label, offset in zip(("reset", "carry"), colors, labels, (-0.16, 0.16), strict=True):
        selected = [fold["policies"][name]["targets"]["forced"]["summary"] for fold in folds.values()]
        rates = [cell["policies"]["check"]["primary"]["12"]["hits"] / cell["targets"] for cell in selected]
        axes[0].bar(x + offset, rates, width=0.28, color=color, label=label)
        for index, cell in enumerate(selected):
            hits = cell["policies"]["check"]["primary"]["12"]["hits"]
            axes[0].text(index + offset, rates[index] + 0.025, f"{hits}/{cell['targets']}", ha="center", fontsize=9)
    axes[0].set(xticks=x, xticklabels=("2022", "2023–2024"), ylim=(0, 0.86))
    axes[0].set_yticks(np.arange(0, 0.81, 0.2), ("0%", "20%", "40%", "60%", "80%"))
    axes[0].set_title("Penmanshiel · Аварии к 12 ч", loc="left")
    axes[0].legend(loc="upper left", fontsize=8)
    metro = data["metropt"]["2022"]["minute"]
    for position, (name, color, label) in enumerate(zip(("reset", "carry"), colors, labels, strict=True)):
        counts = metro["policies"][name]["false"]
        rate = sum(counts) / 1592
        axes[1].barh(position, rate, color=color, height=0.46)
        axes[1].text(rate + 0.002, position, f"{sum(counts)}/1592", va="center", fontsize=9)
    axes[1].axvline(0.05, color="#555555", linestyle="--", linewidth=1)
    axes[1].set(xlim=(0, 0.064), yticks=(0, 1), yticklabels=labels)
    axes[1].invert_yaxis()
    axes[1].set_xticks((0, 0.025, 0.05), ("0", "0,025", "0,05"))
    axes[1].set_title("MetroPT · Ложные адреса за час", loc="left")
    for axis in axes:
        axis.spines[["top", "right"]].set_visible(False)
    fig.suptitle("Память с пересечением границы периода", fontsize=14)
    fig.savefig(HERE / "comparison.png", dpi=165)
    plt.close(fig)


if __name__ == "__main__":
    main()

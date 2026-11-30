"""Plot the held Penmanshiel comparison for E127."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent


def main():
    data = json.loads((HERE.parent / "results/summary.json").read_text(encoding="utf8"))
    cases = data["scada"]["Penmanshiel"]["three_hours"]["policies"]
    keys = ("year_2021", "year_2022", "pooled", "intersection")
    labels = ("Банк 2021", "Банк 2022", "Объединение", "Максимум порогов")
    colors = ("#727c89", "#727c89", "#727c89", "#006484")
    x = np.arange(len(keys))
    fig, (left, right) = plt.subplots(1, 2, figsize=(10, 3.7), layout="constrained")
    for i, key in enumerate(keys):
        a = cases[key]["targets"]["forced"]["summary"]["policies"]["check"]["primary"]
        for deadline, offset, opacity in (("12", -0.14, 0.60), ("24", 0.14, 1.0)):
            hits = a[deadline]["hits"]
            left.bar(i + offset, hits, alpha=opacity, color=colors[i], width=0.24)
            left.text(i + offset, hits + 0.18, str(hits), ha="center", fontsize=8)
    left.set(ylim=(0, 12), ylabel="Из 12 основных аварийных целей")
    left.set_title("Обнаружения к 12 ч и 24 ч", loc="left")
    counts = [cases[key]["pooled"]["global_count"] for key in keys]
    right.bar(x, counts, color=colors, width=0.58)
    for i, count in enumerate(counts):
        right.text(i, count + 0.28, str(count), ha="center", fontsize=9)
    right.set(ylim=(0, 17), ylabel="На 624 полностью штатных сутках")
    right.set_title("Ложные адресные выпуски", loc="left")
    for axis in (left, right):
        axis.set(xticks=x, xticklabels=labels)
        axis.tick_params(axis="x", labelrotation=15)
        axis.spines[["right", "top"]].set_visible(False)
    fig.savefig(HERE / "comparison.png", dpi=165)
    plt.close(fig)


if __name__ == "__main__":
    main()

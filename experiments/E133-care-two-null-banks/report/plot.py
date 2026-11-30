"""Plot the primary CARE comparison from saved counts."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent


def main():
    result = json.loads((HERE.parent / "results/summary.json").read_text(encoding="utf8"))
    cases = result["C"]["schedules"]["hourly"]["recent"]
    names = ("Объединение", "Пересечение", "Сглаживание")
    x = np.arange(len(names))
    fig, (left, right) = plt.subplots(1, 2, figsize=(9, 3.4), layout="constrained")
    keys = ("pooled", "intersection", "smoothed")
    for j, (label, offset, color) in enumerate(
        (("Мощность", -0.16, "#006484"), ("Температура масла", 0.16, "#945639"))
    ):
        false = [cases[key]["false"][j] for key in keys]
        detected = [cases[key]["expected"][j][1] / cases[key]["targets"][j] for key in keys]
        left.bar(x + offset, false, width=0.28, color=color, label=label)
        right.bar(x + offset, detected, width=0.28, color=color)
    left.axhline(13, color="#535961", linestyle="--", linewidth=1, label="Лимит на адрес")
    right.axhline(0.6, color="#535961", linestyle="--", linewidth=1)
    left.set_title("Ложные адреса на 537 сутках", loc="left")
    right.set_title("Доля обнаружений к 24 ч", loc="left")
    right.set(ylim=(0, 0.73), yticks=(0, 0.25, 0.5, 0.6), yticklabels=("0%", "25%", "50%", "60%"))
    left.legend(fontsize=8)
    for axis in (left, right):
        axis.set(xticks=x, xticklabels=names)
        axis.tick_params(axis="x", labelsize=8)
        axis.spines[["top", "right"]].set_visible(False)
    fig.savefig(HERE / "comparison.png", dpi=165)
    plt.close(fig)


if __name__ == "__main__":
    main()

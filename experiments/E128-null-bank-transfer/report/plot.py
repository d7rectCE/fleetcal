"""Plot E128 detection counts and availability of separate banks."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent


def main():
    data = json.loads((HERE.parent / "results/summary.json").read_text(encoding="utf8"))["farms"]
    pairs = (("Penmanshiel", "half"), ("Penmanshiel", "all"), ("Penmanshiel_other", "all"))
    labels = ("5 турбин\nполугодия", "5 турбин\nцелый год", "9 турбин\nцелый год")
    fig, (left, right) = plt.subplots(1, 2, figsize=(10, 3.8), layout="constrained")
    x = np.arange(len(pairs))
    for key, label, offset, color in (
        ("year_2021", "Банк 2021", -0.16, "#657182"),
        ("intersection", "Максимум порогов", 0.16, "#006484"),
    ):
        for i, (farm, group) in enumerate(pairs):
            summary = data[farm]["schedules"]["three_hours"][group]["policies"][key]["targets"]["forced"]["summary"]
            hit = summary["policies"]["check"]["primary"]["24"]["hits"]
            count = summary["targets"]
            fraction = hit / count
            left.bar(x[i] + offset, fraction, width=0.27, color=color, label=label if i == 0 else None)
            left.text(x[i] + offset, fraction + 0.035, f"{hit}/{count}", ha="center", fontsize=8)
    left.set(xticks=x, xticklabels=labels, ylim=(0, 1.08))
    left.set_yticks((0, 0.25, 0.50, 0.75, 1), ("0%", "25%", "50%", "75%", "100%"))
    left.set_title("Penmanshiel · Обнаружения к 24 ч", loc="left")
    left.legend(loc="upper left", fontsize=8)
    nine = data["Penmanshiel_other"]["schedules"]["three_hours"]
    for i, key in enumerate(("half", "all")):
        for j, (policy, color) in enumerate(
            (("year_2020", "#a1aab6"), ("year_2021", "#657182"), ("intersection", "#006484"))
        ):
            cell = nine[key]["policies"][policy]
            total = len(cell["rank"])
            count = cell["ready_cells"]
            position = i + (j - 1) * 0.23
            right.bar(position, count / total, width=0.19, color=color)
            right.text(position, count / total + 0.035, f"{count}/{total}", ha="center", fontsize=8)
    right.set(xticks=(0, 1), xticklabels=("Полугодия", "Целый год"), ylim=(0, 1.18))
    right.set_yticks((0, 0.5, 1), ("0%", "50%", "100%"))
    right.set_title("Девять турбин · Доступные пороги", loc="left")
    right.set_xlabel("В каждой группе слева направо: 2020, 2021, пересечение")
    for axis in (left, right):
        axis.spines[["top", "right"]].set_visible(False)
    fig.savefig(HERE / "comparison.png", dpi=165)
    plt.close(fig)


if __name__ == "__main__":
    main()

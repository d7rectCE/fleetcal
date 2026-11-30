"""Plot E129's three-hour outcomes using the saved evaluation."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent


def main():
    farms = json.loads((HERE.parent / "results/summary.json").read_text(encoding="utf8"))["farms"]
    cases = [("Penmanshiel", "early"), ("Penmanshiel", "late"), ("Penmanshiel_other", "early")]
    labels = ("5 турбин\n2022", "5 турбин\n2023–2024", "9 турбин\n2022")
    chart, (left, right) = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
    x = np.arange(len(cases))
    for name, label, offset, color in (
        ("all", "Годовые", -0.23, "#79818b"),
        ("half", "Полугодовые", 0, "#9d5033"),
        ("wind_intersection", "По ветру", 0.23, "#006484"),
    ):
        for i, (farm, fold) in enumerate(cases):
            cell = farms[farm]["folds"][fold]["schedules"]["three_hours"]["policies"][name]
            summary = cell["targets"]["forced"]["summary"]
            total = summary["targets"]
            hits = summary["policies"]["check"]["primary"]["24"]["hits"]
            present = sum(e["available"]["24"] for e in cell["coverage"]["events"] if e["kind"] == "forced")
            for axis, count in ((left, hits), (right, present)):
                site = x[i] + offset
                fraction = count / total
                axis.bar(site, fraction, width=0.21, color=color, label=label if i == 0 else None)
                axis.text(site, fraction + 0.028, f"{count}/{total}", ha="center", fontsize=8)
    left.legend(loc="upper right", fontsize=8)
    left.set_title("Обнаружено к 24 ч", loc="left")
    right.set_title("Доступен порог до 24 ч", loc="left")
    for axis in (left, right):
        axis.set(ylim=(0, 1.15), xticks=x, xticklabels=labels)
        axis.set_yticks((0, 0.25, 0.5, 0.75, 1), ("0%", "25%", "50%", "75%", "100%"))
        axis.spines[["right", "top"]].set_visible(False)
    chart.savefig(HERE / "comparison.png", dpi=165)
    plt.close(chart)


if __name__ == "__main__":
    main()

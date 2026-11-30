"""Plot routed support and exact upper bounds for E131."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent


def main():
    record = json.loads((HERE.parent / "results/summary.json").read_text(encoding="utf8"))
    fleet = record["Penmanshiel_other"]
    fold = fleet["folds"]["early"]
    cell = fold["schedules"]["three_hours"]
    x = np.arange(len(fleet["members"]))
    labels = [f"WT{a:02}" for a in fleet["members"]]
    fig, (left, right) = plt.subplots(1, 2, figsize=(10, 3.6), layout="constrained")
    left.bar(x, cell["calibration_counts"][2], color="#006484")
    left.axhline(fold["rank_minimum"], color="#9a4e31", linestyle="--", label="Минимум для ранга")
    left.set_title("Объединённая опора резерва", loc="left")
    left.set_ylabel("Штатные сутки")
    left.legend(fontsize=8)
    roles = cell["role_audit"]["direct"]["pooled"]["roles"]["reserve"]["local"]
    right.bar(x, [100 * row["upper_individual"] for row in roles], color="#006484")
    right.axhline(100 * 0.05 / len(x), color="#9a4e31", linestyle="--", label="Адресная квота")
    right.set_title("Верхняя 95%-я граница при IID", loc="left")
    right.set_ylabel("Проценты за резервные сутки")
    right.legend(fontsize=8)
    for ax in (left, right):
        ax.set(xticks=x, xticklabels=labels)
        ax.tick_params(axis="x", labelrotation=40, labelsize=8)
        ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(HERE / "comparison.png", dpi=165)
    plt.close(fig)


if __name__ == "__main__":
    main()

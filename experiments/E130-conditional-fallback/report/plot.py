"""Plot the primary comparison for E130."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent


def main():
    summary = json.loads((HERE.parent / "results/summary.json").read_text(encoding="utf8"))
    policies = summary["Penmanshiel_other"]["folds"]["early"]["three_hours"]["policies"]
    names = ("wind_intersection", "fallback", "recalibrated")
    labels = ("Ветер", "Простой\nрезерв", "Повторная\nкалибровка")
    colors = ("#75828f", "#006484", "#915139")
    fig, (left, right) = plt.subplots(1, 2, figsize=(8.8, 3.7), layout="constrained")
    x = np.arange(len(names))
    for i, (name, color) in enumerate(zip(names, colors, strict=True)):
        cell = policies[name]
        target = cell["targets"]["forced"]["summary"]["policies"]["check"]["primary"]["24"]["hits"]
        coverage = sum(row["available"]["24"] for row in cell["coverage"]["events"] if row["kind"] == "forced")
        left.bar(i - 0.16, target, width=0.28, color=color, label="Найдены" if i == 0 else None)
        left.bar(i + 0.16, coverage, width=0.28, color=color, alpha=0.36, label="Доступны" if i == 0 else None)
        for count, shift in ((target, -0.16), (coverage, 0.16)):
            left.text(i + shift, count + 0.35, str(count), ha="center", fontsize=8)
        risk = cell["risk"]["pooled"]
        for count, shift, opacity in ((risk["global_count"], -0.16, 1), (risk["mixed_count"], 0.16, 0.36)):
            right.bar(i + shift, count, width=0.28, color=color, alpha=opacity)
            right.text(i + shift, count + 0.2, str(count), ha="center", fontsize=8)
    left.set(ylim=(0, 24), ylabel="Из 20 основных целей")
    left.set_title("Найдены и доступны к 24 ч", loc="left")
    left.legend(loc="upper left", fontsize=8)
    right.set(ylim=(0, 12), xlabel="Слева штатные, справа смешанные сутки")
    right.set_title("Ложные адресные тревоги", loc="left")
    for axis in (left, right):
        axis.set(xticks=x, xticklabels=labels)
        axis.spines[["right", "top"]].set_visible(False)
    fig.savefig(HERE / "comparison.png", dpi=165)
    plt.close(fig)


if __name__ == "__main__":
    main()

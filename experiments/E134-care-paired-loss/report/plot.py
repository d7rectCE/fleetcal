"""Summarize the CARE C hourly operating points and archive-only limits."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
RULES = {"raw": "Исходная ошибка", "adjusted": "Взвешенная поправка", "differential": "Полное вычитание"}
COLORS = ("#50648f", "#177763", "#a05525")


def main():
    summary = json.loads((HERE.parent / "results/summary.json").read_text(encoding="utf8"))
    cells = summary["sites"]["C"]["cells"]["hourly"]["prefix"]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.6))
    x = np.arange(2)
    width = 0.22
    for i, (rule, label) in enumerate(RULES.items()):
        item = cells[rule]
        offset = (i - 1) * width
        errors = axes[0].bar(x + offset, item["false"], width, label=label, color=COLORS[i])
        axes[0].bar_label(errors, padding=3)
        addresses = list(item["addresses"].values())
        found = [entry["hits"][-1] / entry["targets"] for entry in addresses]
        detections = axes[1].bar(x + offset, found, width, color=COLORS[i])
        axes[1].bar_label(detections, [f"{e['hits'][-1]}/{e['targets']}" for e in addresses], padding=3)
    axes[0].axhline(13, linestyle="--", color="#444444", linewidth=1)
    axes[0].set(title="Ложные тревоги за 537 штатных суток", ylim=(0, 64))
    axes[1].axhline(0.60, linestyle="--", color="#444444", linewidth=1)
    axes[1].set(title="Доля обнаружений за 24 часа", ylim=(0, 0.70))
    axes[1].set_yticks(np.arange(0, 0.61, 0.2), labels=["0%", "20%", "40%", "60%"])
    for ax in axes:
        ax.set_xticks(x, labels=("Мощность", "Температура масла"))
        ax.spines[["top", "right"]].set_visible(False)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=3, frameon=False)
    fig.subplots_adjust(bottom=0.19, wspace=0.26)
    fig.savefig(HERE / "comparison.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()

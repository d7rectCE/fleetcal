"""Plot expected counts for the nine-address reserve replay."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent


def main():
    data = json.loads((HERE.parent / "results/summary.json").read_text(encoding="utf8"))
    cell = data["Penmanshiel_other"]["folds"]["early"]["three_hours"]
    names = ("deterministic", "smoothed_intersection", "smoothed_pooled")
    labels = ("Обычный\nранг", "Сглаженный,\nдва банка", "Сглаженный,\nобъединение", "Прямой\nрезерв")
    at = np.arange(len(labels))
    results = [cell["policies"][name]["expected"] for name in names] + [cell["direct_hits"]]
    fig, ax = plt.subplots(figsize=(8, 3.8), layout="constrained")
    for j, (label, offset, color) in enumerate((("К 12 ч", -0.16, "#7a8591"), ("К 24 ч", 0.16, "#006484"))):
        hits = [row[j] for row in results]
        ax.bar(at + offset, hits, width=0.28, color=color, label=label)
        for k, value in enumerate(hits):
            ax.text(k + offset, value + 0.24, f"{value:.2f}".rstrip("0").rstrip(".").replace(".", ","), ha="center")
    ax.axhline(12, color="#9b5034", linestyle="--", label="Цель к 24 ч")
    ax.set(xticks=at, xticklabels=labels, ylim=(0, 14), ylabel="Ожидаемые находки из 20")
    ax.set_title("Penmanshiel · Девять турбин, шаг 3 ч", loc="left")
    ax.legend(loc="upper left", ncols=3, fontsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(HERE / "comparison.png", dpi=165)
    plt.close(fig)


if __name__ == "__main__":
    main()

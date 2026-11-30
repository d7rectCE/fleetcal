"""Render the comparison at nominal 0.05 for two randomized held-out collections."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
METHODS = {
    "cusum_grid": "CUSUM, сетка",
    "mean": "Среднее",
    "ks": "KS, ранг",
    "w1": "Wasserstein, ранг",
    "ks_feature_time_bonf": "KS, штатный p",
    "w1_fixed_010": "Wasserstein, порог 0,10",
}


def main():
    frame = pd.read_csv(ROOT / "results/full/summary.csv")
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 4.4), layout="constrained", sharey=True)
    positions = np.arange(len(METHODS))
    for i, (seed, rows) in enumerate(frame.groupby("seed")):
        scores = rows.pivot(index="detector", columns="cooler", values=["flags", "mean_capped_s"]).loc[list(METHODS)]
        y = positions + (2 * i - 1) * 0.17
        args = {"height": 0.32, "color": ("#366889", "#a56948")[i], "label": f"Разбиение {i + 1}"}
        axes[0].barh(y, scores[("flags", 100)], **args)
        axes[1].barh(y, scores[("mean_capped_s", 20)], **args)
    axes[0].set_yticks(positions, METHODS.values())
    axes[0].invert_yaxis()
    axes[0].set(xlabel="Штатные флаги из 40", xlim=(0, 42))
    axes[0].axvline(2, color="0.55", linestyle="--", linewidth=1)
    axes[1].set(xlabel="Время до флага при 20%, с", xlim=(0, 42))
    axes[1].legend(frameon=False, loc="lower right")
    for ax in axes:
        ax.grid(axis="x", alpha=0.18)
    fig.suptitle("Один 60-секундный цикл · все 40 ухудшений обнаружены", fontsize=13)
    fig.savefig(ROOT / "report/benchmark.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()

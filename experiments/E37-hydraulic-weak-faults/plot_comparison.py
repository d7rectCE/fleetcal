"""Compare weak-fault detection and null incidence on the actual later cycles."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent
METHODS = {
    "cusum": ("CUSUM", "#325f7c", "o"),
    "mean": ("Среднее", "#7e5038", "s"),
    "ks": ("KS", "#6361a2", "^"),
    "w1": ("Обычный W1", "#a37825", "P"),
    "phase_mean": ("Фазовое среднее", "#287f70", "D"),
    "phase_w1": ("Фазовый W1", "#24382d", "o"),
}


def main():
    raw = pd.read_csv(ROOT / "results/full/summary.csv").query("sample == 'last' and level == 0.05 and state < 2")
    raw["rate"] = raw["flags"] / raw["cycles"] * 100
    paired = raw.pivot(index=["case", "seed", "detector"], columns="state", values="rate")
    fig, axes = plt.subplots(1, 3, figsize=(10.8, 4.3), sharey=True, layout="constrained")
    for ax, (case, title) in zip(
        axes, (("valve", "Клапан"), ("pump", "Насос"), ("accumulator", "Аккумулятор")), strict=True
    ):
        for method, (label, color, marker) in METHODS.items():
            points = paired.xs((case, method), level=("case", "detector"))
            ax.plot(points[0], points[1], color=color, linewidth=0.9, alpha=0.55)
            if method == "phase_w1":
                ax.scatter(points[0], points[1], label=label, facecolors="none", edgecolors=color, marker=marker, s=125)
            else:
                ax.scatter(points[0], points[1], label=label, c=color, marker=marker, s=50)
        ax.axvline(5, color="0.55", linestyle="--", linewidth=1)
        ax.set(xlabel="Флаги на штатных, %", xlim=(-0.75, 16), ylim=(-4, 106), title=title)
        ax.grid(axis="y", alpha=0.18)
    axes[0].set_ylabel("Слабые изменения с флагом, %")
    fig.suptitle("Последние стабильные циклы · два разбиения соединены линиями", fontsize=13)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncols=3, frameon=False)
    fig.savefig(ROOT / "report/late_cycles.png", dpi=165)
    plt.close(fig)


if __name__ == "__main__":
    main()

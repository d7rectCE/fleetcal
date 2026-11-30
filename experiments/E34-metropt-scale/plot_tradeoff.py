"""Plot the two observed operating points for each candidate at nominal 0.05."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent
STYLES = {
    "level_cusum": ("Уровень · CUSUM", "#244766", "o"),
    "level_ewma": ("Уровень · EWMA", "#244766", "^"),
    "level_mean": ("Уровень · минутное среднее", "#244766", "x"),
    "modulus_cusum": ("Модуль уровня · CUSUM", "#aa7037", "D"),
    "delta_cusum": ("Модуль разности · CUSUM", "#8a506f", "v"),
    "delta_ewma": ("Модуль разности · EWMA", "#8a506f", "s"),
    "joint_cusum": ("Совместный CUSUM", "#1f826e", "P"),
}


def main():
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 4.9), layout="constrained")
    output = ROOT / "results/full"
    for ax, year, total in zip(axes, ("2020", "2022"), (4, 3), strict=True):
        stats = pd.read_csv(output / f"summary-{year}.csv").query("scope == 'group' and level == 0.05")
        events = pd.read_csv(output / f"events-{year}.csv").query("scope == 'group' and level == 0.05")
        if year == "2020":
            events = events[events.span.eq("early")]
        hits = events.groupby("candidate").timely.sum()
        rates = stats.set_index("candidate").proxy_rate.mul(100)
        for key, (label, color, marker) in STYLES.items():
            size = 52 if key != "modulus_cusum" else 92
            ax.scatter(
                rates[key],
                hits[key],
                label=label,
                c=color,
                marker=marker,
                s=size,
                zorder=3 if key != "modulus_cusum" else 2,
            )
        ax.axvline(5, color="0.55", linestyle="--", linewidth=1)
        ax.set(xlim=(0, 7.4), ylim=(-0.25, total + 0.3), xlabel="Флаги вне журнала, %", title=f"MetroPT {year}")
        ax.set_yticks(range(total + 1), [f"{n}/{total}" for n in range(total + 1)])
        ax.grid(axis="y", alpha=0.18)
    axes[0].set_ylabel("Отказы с ранним флагом")
    fig.suptitle("Часовой групповой контроль · номинальный порог 0,05", fontsize=14)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncols=3, frameon=False, fontsize=9)
    fig.savefig(ROOT / "report/tradeoff.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()

"""Draw the operating points for E35 CUSUM on the common observed exposure."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent
STYLES = (
    ("full", "pooled", "Исходный", "#355e78", "o"),
    ("full", "context_subset", "Отбор = L1 0,01", "#2f8876", "D"),
    ("full-unpenalized", "context_scale", "Без штрафа", "#af684f", "^"),
)


def main():
    fig, axes = plt.subplots(1, 2, figsize=(8.8, 4.0), layout="constrained")
    for ax, year, total in zip(axes, ("2020", "2022"), (4, 3), strict=True):
        for run, candidate, label, color, marker in STYLES:
            root = ROOT / "results" / run
            row = (
                pd.read_csv(root / f"paired-{year}.csv")
                .query("detector == 'cusum' and level == 0.05 and candidate == 'context_scale'")
                .iloc[0]
            )
            events = pd.read_csv(root / f"events-{year}.csv")
            events = events.query(
                "scope == 'group' and detector == 'cusum' and level == 0.05 and candidate == @candidate"
            )
            if year == "2020":
                events = events[events.span.eq("early")]
            flags = row.baseline_flags_common if candidate == "pooled" else row.flags_common
            if candidate == "pooled":
                ax.scatter(
                    100 * flags / row.common,
                    events.timely.sum(),
                    facecolors="none",
                    edgecolors=color,
                    linewidths=1.4,
                    label=label,
                    marker=marker,
                    s=154,
                    zorder=4,
                )
            else:
                ax.scatter(100 * flags / row.common, events.timely.sum(), c=color, label=label, marker=marker, s=65)
        ax.axvline(5, color="0.55", linestyle="--", linewidth=1)
        ax.set(xlim=(-0.2, 13), ylim=(-0.32, total + 0.3), xlabel="Флаги вне журнала, %", title=f"MetroPT {year}")
        ax.set_yticks(range(total + 1), [f"{n}/{total}" for n in range(total + 1)])
        ax.grid(axis="y", alpha=0.23)
    axes[0].set_ylabel("Ранние совпадения")
    fig.suptitle("Часовой CUSUM на общих окнах · номинал 0,05", fontsize=13)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncols=3, frameon=False)
    fig.savefig(ROOT / "report/operating_points.png", dpi=165)
    plt.close(fig)


if __name__ == "__main__":
    main()

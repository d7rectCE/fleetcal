"""Plot the monthly upper-tail diagnostics for the office cooling signal."""

from pathlib import Path

import matplotlib
import pandas as pd

matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.ticker import PercentFormatter

ROOT = Path(__file__).resolve().parent


def main():
    monthly = pd.read_csv(ROOT / "results" / "monthly.csv").query(
        "building == 'office' and channel == 'cooling_split' and profile == 'conditional_cdf'"
    )
    counts = monthly.groupby("month")[["observed", "high", "top_limit"]].sum()
    rates = counts[["high", "top_limit"]].div(counts.observed, axis=0)
    ax = rates.rename(columns={"high": "Ранг выше 0,95", "top_limit": "На верхней границе шкалы"}).plot(
        kind="bar", color=["#1d5a90", "#d39145"], figsize=(8.4, 3.7), width=0.8
    )
    ax.axhline(0.05, color="#394746", linestyle="--", linewidth=1, label="5% для точного непрерывного PIT")
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    ax.set(ylim=(0, 1), xlabel="", ylabel="Доля штатных часов", title="Штатные часы офиса, температурный перепад")
    ax.tick_params(axis="x", labelrotation=45)
    ax.legend(loc="upper left", prop={"size": 8})
    ax.figure.tight_layout()
    ax.figure.savefig(ROOT / "results" / "office-tail.png", dpi=170)
    plt.close(ax.figure)


if __name__ == "__main__":
    main()

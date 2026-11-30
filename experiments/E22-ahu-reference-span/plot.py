"""Plot late AHU tail coverage and false alarm rates by fitting window."""

from pathlib import Path

import matplotlib
import pandas as pd

matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.ticker import PercentFormatter

ROOT = Path(__file__).resolve().parent
WINDOWS = ["first_60", "recent_30", "recent_60", "recent_90", "all_180", "spread_60"]
LABELS = ["Первые 60", "Свежие 30", "Свежие 60", "Свежие 90", "Все 180", "60 по полугодию"]


def main():
    output = ROOT / "results"
    diagnostics = pd.read_csv(output / "diagnostics.csv").query(
        "profile == 'conditional_cdf' and channel == 'cooling_split' and part == 'test'"
    )
    rates = diagnostics.groupby(["fit_window", "building"])[["observed", "high"]].sum()
    upper = (rates.high / rates.observed).unstack()
    paired = pd.read_csv(output / "paired.csv").query(
        "profile == 'conditional_cdf' and channel == 'cooling_split' and detector == 'cusum' and q == 0.05"
    )
    false_rate = (paired.assign(rate=paired.common_false / paired.common_null)).pivot(
        index="fit_window", columns="building", values="rate"
    )
    fig, axes = plt.subplots(1, 2, figsize=(10.6, 4.0))
    buildings = {"hospital": "Больница", "office": "Офис"}
    for axis, frame, title in zip(
        axes,
        (upper, false_rate),
        ("Штатные часы выше обученного q95", "Ложные тревоги за сутки на общих окнах"),
        strict=True,
    ):
        view = frame.loc[WINDOWS, list(buildings)].rename(columns=buildings)
        view.index = LABELS
        view.columns.name = None
        view.plot(kind="bar", ax=axis, color=["#467e91", "#d2944b"], width=0.75)
        axis.axhline(0.05, color="#394746", linewidth=1, linestyle="--")
        axis.yaxis.set_major_formatter(PercentFormatter(1))
        axis.set(title=title, xlabel="", ylabel="")
        axis.tick_params(axis="x", labelrotation=55)
    fig.tight_layout()
    fig.savefig(output / "reference-span.png", dpi=170)
    plt.close(fig)


if __name__ == "__main__":
    main()

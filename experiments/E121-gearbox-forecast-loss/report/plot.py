"""Plot E121's registered comparison from the generated summary."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

REPORT = Path(__file__).resolve().parent


def main():
    data = pd.read_csv(REPORT.parent / "results" / "summary.csv", dtype={"section": str})
    primary = data[
        (data.policy == "target_matched")
        & (data.score == "prefix")
        & (data.fleet_size == 2)
        & (data.strength == 1.25)
        & data.schedule.isin(("0.1s", "1s"))
    ]
    figure, axes = plt.subplots(1, 2, figsize=(10.5, 4.8), sharey=True, layout="constrained")
    palette = {"0.1s": "#006380", "1s": "#7A3513"}
    for axis, (address, label) in zip(
        axes, (("log_energy", "Лог энергии"), ("log_band_ratio", "Лог отношения полос")), strict=True
    ):
        rows = primary[primary.address == address]
        keys = list(rows[["section", "seed"]].drop_duplicates().itertuples(index=False, name=None))
        for schedule, offset in (("0.1s", -0.17), ("1s", 0.17)):
            for index, (section, seed) in enumerate(keys):
                one = rows[(rows.section == section) & (rows.seed == seed) & (rows.schedule == schedule)].iloc[0]
                count = int(one.timely_5s)
                size = int(one.target_count)
                rate = count / size
                marker = "x" if not one.local_within else "o"
                axis.scatter(rate, index + offset, marker=marker, color=palette[schedule], s=33)
                axis.annotate(
                    f"{count}/{size}",
                    (rate, index + offset),
                    xytext=(7, -4),
                    textcoords="offset points",
                    color=palette[schedule],
                    fontsize=8,
                )
        axis.axvline(0.60, color="#555555", linestyle="--", linewidth=1)
        axis.set_xlim(-0.035, 0.81)
        axis.set_xticks((0, 0.2, 0.4, 0.6, 0.8), ("0%", "20%", "40%", "60%", "80%"))
        axis.set_yticks(range(len(keys)), [f"{section}, разбиение {i % 2 + 1}" for i, (section, _) in enumerate(keys)])
        axis.grid(axis="y", color="#DDDDDD", linewidth=0.65)
        axis.set_title(label, loc="left", fontsize=11)
    axes[0].invert_yaxis()
    figure.suptitle("Рост конечного MAE на 25% · Обнаружение к 5 с", fontsize=14)
    figure.supxlabel("Синий: 0,1 с     Коричневый: 1 с     ×: локальная квота превышена")
    figure.savefig(REPORT / "detection.png", dpi=165)
    plt.close(figure)


if __name__ == "__main__":
    main()

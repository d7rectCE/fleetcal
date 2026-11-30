"""Plot E23 false flags on the common 512-sample normal periods."""

from pathlib import Path

import matplotlib
import pandas as pd

matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.ticker import PercentFormatter

ROOT = Path(__file__).resolve().parent


def main():
    out = ROOT / "results"
    pairs = (
        pd.read_csv(out / "paired.csv")
        .query("horizon == 512 and q == .05 and channel == 'humidity' and detector == 'cusum'")
        .set_index(["unit", "measurement_mask"])
    )
    rates = (
        pairs[["false_baseline", "false_candidate"]]
        .div(pairs.common_normal, axis=0)
        .rename(columns={"false_baseline": "Медианная норма", "false_candidate": "Условная норма"})
    )
    rates = rates.reindex([(3, "joint"), (3, "local_humidity"), (5, "joint"), (5, "local_humidity")])
    rates.index = ["AHU03\nДва канала", "AHU03\nВлажность", "AHU05\nДва канала", "AHU05\nВлажность"]
    axis = rates.plot(kind="bar", figsize=(7.3, 3.8), color=["#698090", "#c38942"], rot=0)
    axis.axhline(0.05, color="#3e4949", linestyle="--", linewidth=1, label="Цель 5%")
    axis.yaxis.set_major_formatter(PercentFormatter(1))
    axis.set(xlabel="", ylabel="Доля ложных тревог", title="CUSUM влажности на окнах по 512 отсчётов")
    axis.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), ncols=3, frameon=False)
    axis.figure.tight_layout()
    axis.figure.savefig(out / "mask-effect.png", dpi=170)
    plt.close(axis.figure)


if __name__ == "__main__":
    main()

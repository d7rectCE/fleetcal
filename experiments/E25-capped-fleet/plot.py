"""Visualize the measured cost of capping alert counts on hydraulic cycles."""

from pathlib import Path

import matplotlib
import pandas as pd

matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.ticker import PercentFormatter

ROOT = Path(__file__).resolve().parent
LABELS = {
    "uncapped_max": "Без лимита",
    "one_early": "Одна сразу",
    "one_close": "Одна в конце",
    "two_crc": "До двух",
}


def main():
    results = ROOT / "results"
    curves = pd.read_csv(results / "physical_summary.csv").query("bank == 39").set_index(["scenario", "method"])
    methods = list(LABELS)
    figure, (left, right) = plt.subplots(1, 2, figsize=(10.3, 4.0))
    false = curves.loc[("normal", methods), "expected_false"].to_numpy()
    recall = curves.loc[("whole", methods), "fraction_true"].to_numpy()
    colors = ["#87959c", "#3e7786", "#687dae", "#c28546"]
    left.bar(list(LABELS.values()), false, color=colors)
    left.axhline(0.05, label="Бюджет 0,05", color="#394440", linestyle="--")
    left.set(ylabel="Среднее число ложных флагов", title="Штатный цикл")
    left.legend(loc="lower right")
    right.bar(list(LABELS.values()), recall, color=colors)
    right.yaxis.set_major_formatter(PercentFormatter(1))
    right.set(ylim=(0, 0.65), ylabel="Доля отмеченных каналов", title="Эффективность охладителя 20%")
    for axis in (left, right):
        axis.tick_params(axis="x", labelrotation=27)
    figure.tight_layout()
    figure.savefig(results / "alert-cap.png", dpi=170)
    plt.close(figure)


if __name__ == "__main__":
    main()

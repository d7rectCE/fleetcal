"""Plot 720-hour bank sizes under progressively weaker evidence rules."""

from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
from matplotlib import pyplot as plt

ROOT = Path(__file__).resolve().parent
POLICY_LABELS = {
    "telemetry": "Телеметрия",
    "no_forced": "Без остановов",
    "no_stop_1h": "Без остановов ≥1 ч",
    "no_stop_6h": "Без остановов ≥6 ч",
    "mains60": "Генерация по журналу",
}


def main():
    output = ROOT / "results"
    main_bank = pd.read_csv(output / "counts.csv", dtype={"unit": str}).query(
        "horizon == 720 and detector == 'cusum' and policy in ['telemetry', 'mains60']"
    )[["farm", "unit", "policy", "bank"]]
    sensitivity = pd.read_csv(output / "duration_capacity.csv", dtype={"unit": str}).rename(
        columns={"bank_windows": "bank"}
    )
    ready = pd.concat((main_bank, sensitivity[main_bank.columns]), ignore_index=True)
    ready["scope"] = np.where(ready.unit.eq("joint"), "Парк", "Максимум по одной турбине")
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.4), sharey=True)
    for axis, (scope, values) in zip(axes, ready.groupby("scope", sort=False), strict=True):
        bars = values.groupby(["policy", "farm"]).bank.max().unstack().loc[list(POLICY_LABELS)]
        bars.index = [POLICY_LABELS[key] for key in bars.index]
        bars.plot(kind="bar", width=0.75, ax=axis, color=["#43808a", "#dc9657"])
        axis.axhline(19, color="#333b40", linestyle="--", linewidth=1, label="19 блоков для q=0,05")
        axis.set(title=scope, xlabel="", ylim=(0, 26))
        axis.tick_params(axis="x", labelrotation=35)
        axis.legend().remove()
    axes[0].set_ylabel("Блоки по 720 ч в банке")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, ncols=3, loc="upper center", frameon=False, bbox_to_anchor=(0.5, 1.0))
    fig.tight_layout(rect=(0, 0, 1, 0.90))
    fig.savefig(output / "bank-capacity.png", dpi=170)
    plt.close(fig)


if __name__ == "__main__":
    main()

"""Plot the cost of estimating caps and the recorded wind operating points."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
COLORS = {"oracle": "#325f7c", "plugin": "#a76c47", "confidence": "#287d69"}


def main():
    out = ROOT / "results/full"
    sim = pd.read_csv(out / "simulation.csv").query("scenario == 'rise' and unit == 'park' and level == 0.05")
    real = pd.read_csv(out / "wind-summary.csv").query("scope == 'park' and level == 0.05")
    fig, (a, b) = plt.subplots(1, 2, figsize=(10.3, 4.1), layout="constrained")
    x = np.arange(2)
    for method, label in (
        ("oracle", "Истинная граница"),
        ("plugin", "Частота +0,05"),
        ("confidence", "С резервом 0,01"),
    ):
        observed = sim[sim.method.eq(method)].assign(success=lambda d: d.timely / d.n * 100)
        bands = observed.groupby("training").success.agg(["min", "mean", "max"]).reindex([720, 2880])
        a.errorbar(
            x,
            bands["mean"],
            yerr=[bands["mean"] - bands["min"], bands["max"] - bands["mean"]],
            label=label,
            color=COLORS[method],
            marker="o",
            capsize=3,
        )
    a.set_xticks(x, ["720 ч", "2880 ч"])
    a.set(
        ylabel="Своевременное обнаружение, %",
        xlabel="Объём опоры",
        title="Устойчивый рост, известная модель",
        ylim=(-4, 107),
    )
    a.grid(axis="y", alpha=0.22)
    a.legend(loc="upper left", bbox_to_anchor=(0.0, 0.90), frameon=False, fontsize=9)

    farms = ("Kelmarsh", "Penmanshiel")
    for j, (method, label) in enumerate((("plugin", "Частота +0,05"), ("confidence", "С резервом 0,01"))):
        rows = real[real.policy.eq(method)].set_index("farm").reindex(farms)
        bars = b.bar(
            x + (j - 0.5) * 0.22,
            rows.flags_proxy / rows.dates_proxy * 100,
            width=0.19,
            label=label,
            color=COLORS[method],
        )
        b.bar_label(bars, labels=rows.timely.astype(str).tolist(), padding=3, fontsize=10)
    b.axhline(5, color="0.55", linestyle="--", linewidth=1)
    b.set_xticks(x, farms)
    b.set(ylabel="Прокси-флаги, %", title="SCADA · число над столбцом — попадания", ylim=(0, 42))
    b.legend(loc="upper right", frameon=False, fontsize=9)
    b.grid(axis="y", alpha=0.22)
    fig.savefig(ROOT / "report/cap_evidence.png", dpi=165)
    plt.close(fig)


if __name__ == "__main__":
    main()

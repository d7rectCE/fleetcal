"""Plot the synthetic null and the held-out park operating points."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent


def main():
    folder = ROOT / "results/full"
    nulls = pd.read_csv(folder / "synthetic.csv", keep_default_na=False).query("scenario == 'null' and unit == 'group'")
    wind = pd.read_csv(folder / "wind-summary.csv").query("scope == 'park' and level == 0.05")
    fig, (a, b) = plt.subplots(1, 2, figsize=(10.2, 4.6), layout="constrained")
    ticks = np.arange(2)
    targets = (0.0005, 0.05)
    for j, (policy, label, color) in enumerate(
        (("correct", "Условная граница", "#2b806a"), ("marginal", "Общая вероятность", "#ad5e46"))
    ):
        values = nulls[nulls.policy.eq(policy)].groupby("level").rate.mean().reindex(targets)
        a.scatter(
            ticks + 0.055 * (2 * j - 1), 100 * values, label=label, color=color, marker="o" if j == 0 else "^", s=58
        )
    a.scatter(ticks, np.array(targets) * 100, label="Номинал", marker="_", s=260, color="#3e4650")
    a.set(yscale="log", ylabel="Парковые флаги в нуле, %", title="Известный синтетический нуль")
    a.set_xticks(ticks, ("0,0005", "0,05"))
    a.set_xlabel("Номинал")
    a.grid(axis="y", alpha=0.2)
    a.legend(loc="center left", frameon=False)

    groups = ("Kelmarsh", "Penmanshiel")
    colors = ("#5a7487", "#2b806a", "#a6764c")
    policies = ("constant_05", "conditional_05", "conditional_15")
    labels = ("Общая +0,05", "Условная +0,05", "Условная +0,15")
    for i, (policy, label, color) in enumerate(zip(policies, labels, colors, strict=True)):
        rows = wind[wind.policy.eq(policy)].set_index("farm").reindex(groups)
        y = (rows.flags_proxy / rows.dates_proxy).to_numpy() * 100
        x = ticks + (i - 1) * 0.22
        b.bar(x, y, width=0.19, label=label, color=color)
        for at, height, hits in zip(x, y, rows.timely, strict=True):
            b.annotate(
                str(hits), (at, height), xytext=(0, 3), textcoords="offset points", ha="center", va="bottom", fontsize=9
            )
    b.axhline(5, color="#666e75", linestyle="--", linewidth=1)
    b.set_xticks(ticks, groups)
    b.set(ylabel="Флаги вне журнала остановов, %", title="Два парка · числа над столбцами — попадания")
    b.grid(axis="y", alpha=0.2)
    b.legend(loc="upper right", frameon=False)
    fig.savefig(ROOT / "report/conditional_evidence.png", dpi=165)
    plt.close(fig)


if __name__ == "__main__":
    main()

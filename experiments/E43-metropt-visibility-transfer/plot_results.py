"""Show why abstaining in the rare visibility class changed aggregate flags."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
POLICIES = ["shared_sync", "shared_sync_context"]
TITLES = {"fixed": "Постоянная норма", "mode": "Режимная норма"}


def main():
    data = pd.read_csv(ROOT / "results" / "full" / "context.csv")
    data = data.query("detector == 'cusum' and level == 0.05 and policy in @POLICIES")
    fig, axes = plt.subplots(1, 2, figsize=(9.3, 3.9), layout="constrained")
    colors = {True: "#246f60", False: "#bc7948"}
    positions = np.arange(4)
    labels = ["Постоянная\nобщий банк", "Постоянная\nдва банка", "Режимная\nобщий банк", "Режимная\nдва банка"]
    index = pd.MultiIndex.from_product([list(TITLES), POLICIES], names=["profile", "policy"])
    common = data[data.prior_panel_75].set_index(["profile", "policy"]).loc[index]
    rare = data[~data.prior_panel_75].set_index(["profile", "policy"]).loc[index]
    bars = axes[0].bar(positions, rare.release, color=colors[False], width=0.64)
    axes[0].bar_label(bars, padding=3)
    axes[0].set_title("Доступные прокси-часы редкого класса", loc="left")
    axes[0].set_ylim(0, 56)
    axes[1].bar(positions, common.flag, color=colors[True], width=0.64, label="Обычный класс")
    axes[1].bar(positions, rare.flag, bottom=common.flag, color=colors[False], width=0.64, label="Редкий класс")
    for x, count in zip(positions, common.flag + rare.flag, strict=True):
        axes[1].text(x, count + 3, str(count), ha="center", va="bottom", fontsize=9)
    axes[1].set_title("Прокси-флаги в обоих классах", loc="left")
    axes[1].set_ylim(0, 130)
    axes[1].legend(loc="upper left", frameon=False, fontsize=8)
    for ax in axes:
        ax.set_xticks(positions, labels, fontsize=8)
        ax.spines[["top", "right"]].set_visible(False)
        ax.set_axisbelow(True)
        ax.grid(axis="y", alpha=0.2)
    fig.suptitle("MetroPT-3 · часовой CUSUM при q = 0,05")
    fig.savefig(ROOT / "report" / "visibility.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()

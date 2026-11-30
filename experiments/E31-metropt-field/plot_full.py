"""Plot the pivotal group comparison from the verified full archive."""

from pathlib import Path

import matplotlib
import pandas as pd

matplotlib.use("Agg")
from matplotlib import pyplot as plt

ROOT = Path(__file__).resolve().parent
FULL = ROOT / "results" / "full"
LATE = ROOT.parent / "E41-metropt-observation-support" / "results" / "late"
SCOPE = "scope == 'group' and detector == 'cusum' and minutes == 60 and level == .05"


def show(ax, data, labels, title):
    numerator = data.proxy_null_flags.to_numpy()
    denominator = data.proxy_null_available.to_numpy()
    bars = ax.bar(range(len(data)), 100 * numerator / denominator, width=0.65, color="#276f79")
    ax.bar_label(bars, [f"{k}/{n}" for k, n in zip(numerator, denominator, strict=True)], padding=4, fontsize=9)
    ax.set_xticks(range(len(data)), labels, fontsize=9)
    ax.set_ylim(0, 2.05)
    ax.set_title(title, loc="left")
    ax.grid(axis="y", alpha=0.2)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)


def main():
    full = pd.read_csv(FULL / "summary.csv").query(SCOPE).set_index("profile")
    late = pd.read_csv(LATE / "summary.csv").query(SCOPE + " and profile == 'mode'").set_index("policy")
    figure, axes = plt.subplots(1, 2, figsize=(11.8, 3.9), sharey=True, layout="constrained")
    show(
        axes[0],
        full.loc[["fixed", "clock", "mode", "mode_clock"]],
        ["Постоянная", "Календарная", "Режимная", "Совместная"],
        "E31 · четыре нормы",
    )
    show(
        axes[1],
        late.loc[["legacy", "shared_sync", "shared_sync_context"]],
        ["Исходная", "Синхронный допуск", "Два банка"],
        "E41 · поздняя проверка режима",
    )
    axes[0].set_ylabel("Прокси-флаги на 100 доступных часов")
    figure.suptitle("MetroPT 2022 · групповой CUSUM, 60 мин, номинал 0,05")
    figure.savefig(FULL / "cusum-comparison.png", dpi=140)
    plt.close(figure)


if __name__ == "__main__":
    main()

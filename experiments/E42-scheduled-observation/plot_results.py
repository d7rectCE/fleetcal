"""Plot availability and weak-pump detection from the scheduled-observation replay."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
CASES = [
    ("full", "guarded", "Полное расписание"),
    ("staggered", "mixed", "Разнесённое · общий банк"),
    ("staggered", "same", "Разнесённое · совпадающая история"),
    ("staggered", "sync", "Разнесённое · синхронный выпуск"),
    ("staggered", "guarded", "Разнесённое · проекция банка"),
    ("early_gap", "guarded", "Плановое начало без канала"),
    ("unexpected", "guarded", "Неожиданный пропуск · остановка"),
]


def main():
    table = pd.read_csv(ROOT / "results" / "full" / "summary.csv")
    weak = table.query("component == 'pump' and detector == 'cusum' and sample == 'last' and state == 1 and q == 0.05")
    keys = [(mask, policy) for mask, policy, _ in CASES]
    labels = [caption for _, _, caption in CASES]
    fig, axes = plt.subplots(1, 2, sharex=True, figsize=(9.8, 4.7))
    positions = np.arange(len(keys))
    for panel, seed, title in zip(
        axes, sorted(weak.seed.unique()), ("Разбиение 371071", "Разбиение 371072"), strict=True
    ):
        group = weak[weak.seed == seed].set_index(["scenario", "policy"]).loc[keys]
        panel.barh(positions, group.available, color="#dbe5ed", label="Доступное решение")
        bars = panel.barh(positions, group["flags"], color="#237c6a", label="Тревога")
        panel.bar_label(bars, [str(value) if value else "" for value in group["flags"]], padding=4)
        panel.invert_yaxis()
        panel.set_title(title, loc="left", fontsize=11)
        panel.set_yticks(positions, labels if panel is axes[0] else [])
        panel.set_xlim(0, 44)
        panel.set_xlabel("Циклы из 40", fontsize=9)
        panel.grid(axis="x", alpha=0.2)
        panel.set_axisbelow(True)
        panel.spines[["top", "right", "left"]].set_visible(False)
    fig.suptitle("ZeMA · обнаружение слабой утечки насоса за 60 с при q = 0,05", x=0.56, fontsize=13)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncols=2, frameon=False)
    fig.subplots_adjust(left=0.36, right=0.97, top=0.84, bottom=0.19, wspace=0.14)
    fig.savefig(ROOT / "report" / "pump.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()

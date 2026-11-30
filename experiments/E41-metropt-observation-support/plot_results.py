"""Plot the group and address effects of observation conditioning on MetroPT."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
ORDER = ["legacy", "shared_sync", "shared_sync_context"]
LABELS = ["Исходная схема", "Общий допуск", "Допуск и два банка"]
QUERY = "profile == 'mode' and detector == 'cusum' and minutes == 60"


def main():
    source = ROOT / "results" / "full"
    group = (
        pd.read_csv(source / "summary.csv")
        .query(QUERY + " and scope == 'group' and level == 0.05")
        .set_index("policy")
        .loc[ORDER]
    )
    addressed = pd.read_csv(source / "address.csv").query(QUERY).set_index("policy").loc[ORDER]
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 4.1), layout="constrained")
    displays = (
        (group.proxy_null_flags, group.proxy_null_available, "Группа", "Прокси-флаги на 100 доступных часов"),
        (
            addressed.complete_panel_flags,
            addressed.complete_address_panels,
            "Отдельные каналы",
            "Прокси-флаги на 100 полных адресных панелей",
        ),
    )
    for ax, (counts, available, title, unit) in zip(axes, displays, strict=True):
        rates = 100 * counts / available
        bars = ax.bar(np.arange(len(ORDER)), rates, color=["#8a9eac", "#5c7d91", "#166c61"], width=0.64)
        ax.bar_label(bars, [f"{k}/{n}" for k, n in zip(counts, available, strict=True)], padding=4)
        ax.axhline(5, lw=1, color="#373737", ls="--", label="Бюджет 0,05")
        ax.set_ylim(0, 6.6)
        ax.set_xticks(range(len(ORDER)), LABELS, fontsize=8)
        ax.set_title(title, loc="left")
        ax.set_ylabel(unit, fontsize=9)
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", alpha=0.2)
        ax.set_axisbelow(True)
    axes[0].legend(frameon=False, loc="upper left")
    fig.suptitle("MetroPT · часовой CUSUM с режимной нормой")
    report = ROOT / "report"
    report.mkdir(exist_ok=True)
    fig.savefig(report / "observation.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()

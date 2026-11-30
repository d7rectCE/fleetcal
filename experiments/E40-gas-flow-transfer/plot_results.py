"""Plot forward false flags, availability and detection by detector and bank."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
LABELS = {
    "phase_all": "Фаза · общий банк",
    "ridge_all": "Фаза и состав · общий банк",
    "phase_support": "Фаза · в области составов",
    "ridge_support": "Фаза и состав · в области составов",
    "ridge_class": "Фаза и состав · точный класс",
}


def main():
    data = pd.read_csv(ROOT / "results" / "full" / "summary.csv")
    forward = data[(data.split == "forward") & (data.q == 0.05)]
    fig, axes = plt.subplots(2, 2, figsize=(10.4, 5.8), sharex=True)
    positions = np.arange(len(LABELS))
    for row, (detector, title) in enumerate((("cusum", "CUSUM"), ("mean5", "Среднее 5 с"))):
        block = forward[forward.detector == detector].set_index(["case", "policy"])
        normal = block.loc["matched"].reindex(LABELS)
        far = block.loc["far"].reindex(LABELS)
        axes[row, 0].barh(positions, normal.available, color="#dbe6ef", label="Решение доступно")
        axes[row, 0].barh(positions, normal["flags"], color="#bd534b", label="Ложный флаг")
        axes[row, 1].barh(positions, far["flags"], color="#a5d0c3", label="Флаг за 300 с")
        axes[row, 1].barh(positions, far.early, color="#237e6d", label="Флаг за 150 с")
        axes[row, 0].set_yticks(positions, list(LABELS.values()), fontsize=9)
        axes[row, 1].set_yticks(positions, [])
        axes[row, 0].set_title(f"{title} · правильный состав", loc="left", fontsize=11)
        axes[row, 1].set_title(f"{title} · сильное несоответствие", loc="left", fontsize=11)
        for ax in axes[row]:
            ax.invert_yaxis()
            ax.set_xlim(0, 19.6)
            ax.set_xticks([0, 5, 10, 15, 19])
            ax.grid(axis="x", alpha=0.2)
            ax.set_axisbelow(True)
            ax.spines[["top", "right", "left"]].set_visible(False)
    for ax in axes[-1]:
        ax.set_xlabel("Число пусков из 19")
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.29), frameon=False, ncols=2, fontsize=8)
    fig.suptitle("Газовые датчики · проверка на поздних пусках при q = 0,05", x=0.58, fontsize=13)
    fig.subplots_adjust(left=0.33, right=0.98, top=0.88, bottom=0.19, wspace=0.14, hspace=0.44)
    output = ROOT / "report" / "forward.png"
    output.parent.mkdir(exist_ok=True)
    fig.savefig(output, dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()

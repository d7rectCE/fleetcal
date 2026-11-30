"""Render coverage against the registered E88 evaluation requirements."""

import json
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent


def main():
    output = HERE / "results"
    result = json.loads((output / "summary.json").read_text(encoding="utf-8"))["farms"]
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.5), layout="constrained")
    for ax, (farm, data) in zip(axes, result.items(), strict=True):
        values = [data["roles"][year] for year in ("2023", "2024")]
        columns = np.arange(2)
        ax.bar(columns - 0.16, [x["all_normal"] for x in values], 0.3, color="C0", label="Штатные сутки парка")
        ax.bar(columns + 0.16, [x["mixed"] for x in values], 0.3, color="C1", label="Смешанные сутки")
        ax.axhline(60, color="C0", ls="--", alpha=0.6)
        ax.axhline(30, color="C1", ls="--", alpha=0.6)
        ax.set_xticks(columns, [2023, 2024])
        ax.set_title(farm)
    axes[0].set_ylabel("Сутки с наблюдаемым статусом")
    axes[0].legend(fontsize=8)
    fig.savefig(output / "coverage.png", dpi=145)
    plt.close(fig)


if __name__ == "__main__":
    main()

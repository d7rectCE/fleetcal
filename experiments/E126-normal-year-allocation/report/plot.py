"""Plot selected E126 quotas and observed risk on the primary replay."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent


def main():
    data = json.loads((HERE.parent / "results/summary.json").read_text(encoding="utf8"))["Penmanshiel"]
    primary = data["schedules"]["three_hours"]
    fig, (left, right) = plt.subplots(1, 2, figsize=(10, 3.8), layout="constrained")
    x = np.arange(len(data["members"]))
    names = [f"WT{number}" for number in data["members"]]
    quotas = np.asarray(primary["quota"]) / 1200
    y2024 = primary["years"]["2024"]
    observed = np.asarray(y2024["local_false"]) / y2024["healthy_days"]
    left.barh(x, observed, height=0.57, color="#006484", label="Выпуски за сутки")
    left.scatter(quotas, x, marker="|", s=200, color="#9d4f32", label="Квота")
    left.set(yticks=x, yticklabels=names, xlim=(0, 0.020))
    left.invert_yaxis()
    left.set_title("Penmanshiel · Нагрузка по адресам в 2024", loc="left")
    left.legend(loc="upper right", fontsize=8)
    selected = [
        next(row["worst_ratio"] for row in items if row["quota"] == q)
        for items, q in zip(primary["development_audit"], primary["quota"], strict=True)
    ]
    right.bar(x, selected, width=0.5, color="#006484")
    right.axhline(1, color="#9d4f32", linewidth=1, linestyle="--")
    right.set(xticks=x, xticklabels=names, ylabel="Частота / квота", ylim=(0, 3.2))
    right.set_title("Худший результат на разработке", loc="left")
    for axis in (left, right):
        axis.spines[["right", "top"]].set_visible(False)
    fig.savefig(HERE / "comparison.png", dpi=165)
    plt.close(fig)


if __name__ == "__main__":
    main()

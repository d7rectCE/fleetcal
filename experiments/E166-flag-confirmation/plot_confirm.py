"""Sensitivity under declared error thresholds. No parameter tuning."""

import csv


def draw(report):
    import matplotlib as mpl

    mpl.use("Agg")
    import matplotlib.pyplot as plt

    with (report / "decisions.csv").open(encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    scenarios = ["one45", "one25", "pulse"]
    labels = ["45% постоянно", "25% постоянно", "45% на 24 шага"]
    fig, ax = plt.subplots(figsize=(10.5, 4.4))
    fig.subplots_adjust(left=0.24, right=0.887, bottom=0.185, top=0.745)
    fig.text(0.035, 0.90, "Когда хватает подтверждения после флага", fontsize=16, weight="bold", color="#172f47")
    fig.text(
        0.035,
        0.825,
        "Одна изменённая модель   /   срок 192 наблюдения   /   по 8 000 парков на строку",
        size=11,
        color="#455b70",
    )
    for j, (method, color, label) in enumerate(
        [("local100", "#096f67", "Адрес, порог 0,0005"), ("global5", "#476da0", "Парк из пяти, порог 0,05")]
    ):
        vals = []
        for s in scenarios:
            chosen = [r for r in rows if r["method"] == method and r["scenario"] == s]
            assert len(chosen) == 2
            vals.append(100 * sum(int(r["correct"]) for r in chosen) / sum(int(r["n"]) for r in chosen))
        bars = ax.barh([i + (-0.17 if j == 0 else 0.17) for i in range(3)], vals, height=0.27, color=color, label=label)
        ax.bar_label(
            bars, labels=[f"{v:.2f} %".replace(".", ",") for v in vals], padding=6, fontsize=10.5, color="#172f47"
        )
    ax.set(xlim=(0, 102), xticks=[0, 20, 40, 60, 80, 100], yticks=[0, 1, 2], yticklabels=labels, ylim=(2.51, -0.51))
    ax.tick_params(length=0, pad=8, colors="#233950")
    ax.spines[:].set_visible(False)
    ax.grid(axis="x", color="#dfe6ea")
    ax.set_axisbelow(True)
    fig.legend(ncol=2, frameon=False, loc="lower center", bbox_to_anchor=(0.56, 0.00), fontsize=10)
    fig.savefig(report / "sensitivity.png", dpi=150)
    plt.close(fig)

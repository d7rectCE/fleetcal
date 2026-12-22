"""Paired counts on archived, not necessarily healthy series."""

import csv


def draw(report):
    import matplotlib as mpl

    mpl.use("Agg")
    import matplotlib.pyplot as plt

    with (report / "archive.csv").open(encoding="utf-8") as file:
        data = {(r["method"], r["condition"]): r for r in csv.DictReader(file) if r["scope"] == "local"}
    names = ["raw", "instant", "pending", "free", "adwin", "adwin_pending"]
    labels = [
        "PH, исходный флаг",
        "PH, p в такт флага",
        "PH, p с подтверждением",
        "M1 без отбора флагов",
        "ADWIN, исходный флаг",
        "ADWIN, p с подтверждением",
    ]
    n = data["pending", "one"]["n"]
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
    fig.subplots_adjust(left=0.30, right=0.96, bottom=0.18, top=0.75, wspace=0.22)
    fig.text(0.028, 0.90, "Сужение прогнозного интервала вдвое", weight="bold", size=16, color="#172f47")
    fig.text(0.028, 0.827, f"AUDUSD   /   {n} парных фрагментов   /   срок 192 наблюдения", size=11, color="#455b70")
    for col, (s, key, title, color) in enumerate(
        [
            ("base", "alarms", "Решения без вмешательства", "#72889b"),
            ("one", "added", "Новые своевременные решения", "#007966"),
        ]
    ):
        axis = ax[col]
        vals = [int(data[name, s][key]) for name in names]
        bars = axis.barh(range(len(names)), vals, color=color, height=0.54)
        axis.bar_label(bars, padding=4, fontsize=10, color="#172f47")
        axis.set(
            xlim=(0, 95), xticks=[0, 20, 40, 60, 80], yticks=range(len(names)), yticklabels=labels, ylim=(5.65, -0.65)
        )
        axis.spines[:].set_visible(False)
        axis.tick_params(length=0, pad=6, colors="#233950")
        axis.set_title(title, fontsize=11, loc="left", pad=9, color="#172f47", weight="bold")
        axis.grid(axis="x", c="#dfe6ea")
        axis.set_axisbelow(True)
    fig.text(
        0.028,
        0.035,
        "Фон без разметки штатности. Новые решения считаются по тем же фрагментам, без вычитания потерь.",
        size=9.5,
        color="#455b70",
    )
    fig.savefig(report / "archive.png", dpi=150)
    plt.close(fig)

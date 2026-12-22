"""Summarise the frozen paired comparisons, and draw the timing chart."""

from pathlib import Path

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

folder = Path(__file__).resolve().parent
raw = folder / "results"
out = folder / "report"
out.mkdir(exist_ok=True)
n = pd.read_csv(raw / "null.csv")
p = pd.read_csv(raw / "power.csv")
main = n[n.stress == 0]
q = p[(p.scenario == "shift") & (p.group == "one")]
cols = ["k", "rho", "method"]
comparison = main.merge(q, on=["seed", *cols], suffixes=("_null", "_mix"))
summary = comparison.groupby(cols).agg(
    ev_min=("ev_null", "min"),
    ev_max=("ev_null", "max"),
    comparable=("near", "min"),
    timely_min=("timely", "min"),
    timely_max=("timely", "max"),
    hit_min=("hit", "min"),
    hit_max=("hit", "max"),
    median_min=("median", "min"),
    median_max=("median", "max"),
)
summary.to_csv(out / "comparison.csv")

navy = "#18364D"
green = "#00796F"
gold = "#AE4D1D"
grey = "#435F72"
mpl.rcParams.update(
    {
        "font.size": 10,
        "font.family": "DejaVu Sans",
        "text.color": navy,
        "xtick.color": grey,
        "ytick.color": navy,
        "axes.labelcolor": grey,
        "pdf.fonttype": 42,
    }
)
fig = plt.figure(figsize=(11.5, 6.45), facecolor="white")
fig.text(0.055, 0.928, "FLEETCAL    /    E290      •      СИНТЕТИЧЕСКИЕ ПАРКИ", color=green, weight="bold", size=10)
fig.text(0.055, 0.853, "Какую долю ухудшений нашли за 192 часа и к закрытию", size=19, weight="bold")
fig.text(
    0.055,
    0.797,
    "Один сдвиг +1σ с часа 361  ·  общий фактор ρ = 0,5  ·  по 1000 парков в каждой из двух серий",
    size=11,
    color=grey,
)
methods = {
    "matched": "MAE после флага¹",
    "free": "MAE без флага",
    "mean": "Средняя на закрытии",
    "daymax": "Пик суточной MAE²",
    "white": "Обеление + CUSUM",
    "cusum": "CUSUM",
}
for j, k in enumerate([10, 100]):
    ax = fig.add_axes([0.245 + j * 0.385, 0.265, 0.316, 0.39])
    axis = summary.loc[k, 0.5]
    for i, method in enumerate(methods):
        a = axis.loc[method]
        y = 5 - i
        end = 50 * (a.hit_min + a.hit_max)
        soon = 50 * (a.timely_min + a.timely_max)
        ax.barh(y, end, color="#C6DFE4", height=0.52)
        ax.barh(y, soon, color=green, height=0.52)
        ax.text(
            102,
            y,
            f"{soon:.1f} / {end:.1f}".replace(".", ","),
            va="center",
            size=9.5,
            weight="bold",
            color=navy if a.comparable else gold,
        )
    ax.set_xlim(0, 142)
    ax.set_ylim(-0.5, 5.5)
    ax.set_xticks([0, 25, 50, 75, 100], ["0", "25", "50", "75", "100%"])
    ax.set_yticks(range(6), list(methods.values())[::-1] if j == 0 else [""] * 6)
    ax.tick_params(length=0, pad=6)
    ax.set_axisbelow(True)
    ax.grid(axis="x", color="#DDE6EB")
    ax.spines[:].set_visible(False)
    ax.set_title(f"{k} моделей", loc="left", size=13, pad=10, weight="bold")
fig.text(0.055, 0.173, "■  За 192 часа", color=green, weight="bold")
fig.text(0.226, 0.173, "■  Позднее, до закрытия", color="#528391", weight="bold")
fig.text(0.50, 0.173, "Числа: в срок / всего к закрытию, % · среднее двух серий", size=9)
fig.text(
    0.055,
    0.113,
    "¹ Выровненный вариант, не основной open.   ² Максимум суточных MAE на флагах за 720 ч.",
    size=9.5,
    color=grey,
)
fig.text(
    0.055,
    0.066,
    "Для всех шести правил нагрузка сопоставима с выровненной MAE: интервал разности в пределах ±0,010.",
    size=9.5,
    color=grey,
)
fig.savefig(out / "timing.png", dpi=165)
plt.close(fig)

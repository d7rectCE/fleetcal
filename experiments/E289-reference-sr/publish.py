"""Build the E289 results tables and figure from the recorded CSV, without resimulation."""

import csv
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

base = Path(__file__).resolve().parent
folder = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else base / "results"
dest = folder.parent / "report" if folder == base / "results" else folder / "report"
dest.mkdir(exist_ok=True)
with (folder / "summary.csv").open(encoding="utf8") as f:
    rows = {(r["case"], r["seed"], r["method"]): r for r in csv.DictReader(f)}
with (folder / "paired.csv").open(encoding="utf8") as f:
    pairs = {(r["case"], r["left"], r["right"]): r for r in csv.DictReader(f) if r["seed"] == "both"}
labels = {
    "safe": "SR, 529 стартов",
    "full": "SR, 720 стартов",
    "plug": "Подстановка E288",
    "equal": "Подстановка при близкой нагрузке",
    "tuned": "SR со сниженным порогом",
    "nominal": "Подстановка с порогом 1 440 000",
    "solo": "Одна история",
    "oracleA": "Фиксированная норма A",
    "meanA": "Средняя по блокам, норма A",
}
cases = {
    "A": "Норма A",
    "B": "Норма B",
    "C": "Норма C",
    "AQ": "5 смен A → Q",
    "BQ": "5 смен B → Q",
    "hetero": "Разные нормы в группе",
}


def fmt(x, scale=1):
    return format(float(x) * scale, ".2f" if scale == 100 else ".5f").replace(".", ",")


def ci(row, name, scale=1):
    z = [fmt(row[name + s], scale) if row[name + s] else "—" for s in ("", "_lo", "_hi")]
    return f"{z[0]} [{z[1]}; {z[2]}]"


lines = [
    "# E289 · Числовые таблицы",
    "",
    "В квадратных скобках — 95% интервалы по независимым паркам. Доля в срок — среди изменившихся адресов. Нагрузка — число ложных адресов на парк за 720 тактов.",
    "",
    "## Нагрузка и доля в срок",
    "",
    "| Вариант | E[V], A | E[V], B | В срок A → Q, % | В срок B → Q, % |",
    "|---|---:|---:|---:|---:|",
]
for k, v in labels.items():
    fields = [ci(rows[c, "both", k], "EV") for c in ("A", "B")] + [
        ci(rows[c, "both", k], "hit", 100) for c in ("AQ", "BQ")
    ]
    lines.append("| " + " | ".join([v, *fields]) + " |")
lines += [
    "",
    "## Основной вариант с 529 стартами",
    "",
    "| Сценарий | Парков | Ложных адресов | E[V] | Без запаса у штатных, % |",
    "|---|---:|---:|---:|---:|",
]
for c, label in cases.items():
    r = rows[c, "both", "safe"]
    lines.append("| " + " | ".join([label, r["parks"], r["false"], ci(r, "EV"), ci(r, "empty_null", 100)]) + " |")
lines += [
    "",
    "## Парные разности: слева минус справа",
    "",
    "| Сравнение | Δ E[V], A | Δ доли в срок A → Q, п.п. |",
    "|---|---:|---:|",
]
for k, j in [("safe", "plug"), ("safe", "equal"), ("tuned", "plug"), ("safe", "full")]:
    lines.append(
        "| "
        + " | ".join([labels[k] + " − " + labels[j], ci(pairs["A", k, j], "EV"), ci(pairs["AQ", k, j], "hit", 100)])
        + " |"
    )
lines += [
    "",
    "## Повторяемость основного варианта",
    "",
    "| Сид | E[V], A | В срок A → Q, % | В срок B → Q, % |",
    "|---|---:|---:|---:|",
]
for seed in ("28911", "28912"):
    lines.append(
        "| "
        + " | ".join(
            [
                seed,
                ci(rows["A", seed, "safe"], "EV"),
                ci(rows["AQ", seed, "safe"], "hit", 100),
                ci(rows["BQ", seed, "safe"], "hit", 100),
            ]
        )
        + " |"
    )
(dest / "tables.md").write_text("\n".join(lines) + "\n", encoding="utf8")

ink = "#192e46"
fig, ax = plt.subplots(figsize=(9, 4.4))
fig.subplots_adjust(left=0.30, right=0.97, top=0.76, bottom=0.18)
fig.text(0.035, 0.89, "Когда групповой SR удерживает бюджет", fontsize=17, weight="bold", color=ink)
fig.text(
    0.035,
    0.81,
    "Ложные адреса на парк из 100 моделей за 720 наблюдений  •  вариант с 529 стартами",
    fontsize=10,
    color=ink,
)
for y, (c, label) in enumerate(cases.items()):
    r = rows[c, "both", "safe"]
    z, lo, hi = [float(r["EV" + s]) for s in ("", "_lo", "_hi")]
    color = "#ba4426" if c == "hetero" else "#007d73"
    ax.hlines(y, 0, z, color=color, lw=6, alpha=0.22)
    ax.errorbar(z, y, xerr=[[z - lo], [hi - z]], fmt="o", ms=6, capsize=3, color=color)
    ax.text(
        max(0.054, hi + 0.003), y, format(z, ".5f").replace(".", ","), color=color, size=10, va="center", weight="bold"
    )
ax.set_yticks(range(6), list(cases.values()))
ax.set_xticks([0, 0.025, 0.05, 0.075, 0.1, 0.125], ["0", "0,025", "0,05", "0,075", "0,10", "0,125"])
ax.set_xlim(0, 0.14)
ax.set_ylim(5.5, -0.5)
ax.axvline(0.05, ls="--", color=ink, lw=1)
ax.spines[:].set_visible(False)
ax.grid(axis="x", color="#d9e3ed", lw=0.6)
ax.set_axisbelow(True)
ax.tick_params(length=0, pad=6, colors=ink)
fig.text(
    0.035,
    0.036,
    "Отрезки — 95% интервалы по паркам. Пунктир — лимит 0,05. В последней строке нарушено условие общей нормы.",
    color=ink,
    size=9,
)
fig.savefig(dest / "risk.png", dpi=150)

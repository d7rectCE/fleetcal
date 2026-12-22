"""Rebuild report tables and figures from saved outputs, with no simulation."""

import hashlib
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
BLUE = "#25455e"
TEAL = "#007d70"
RED = "#b44e31"


def bundle(n):
    base = next(HERE.parent.glob(f"E{n}-*"))
    f = base / "results/summary.json"
    data = json.loads(f.read_bytes())
    assert hashlib.sha256((base / "results/cases.jsonl").read_bytes()).hexdigest() == data["hashes"]["cases.jsonl"]
    report = base / "report"
    report.mkdir(exist_ok=True)
    return data, report


def bars(folder, title, labels, values, groups):
    fig, ax = plt.subplots(figsize=(9, 4.4))
    x = np.arange(len(labels))
    for j, (row, label, color) in enumerate(zip(values, groups, (TEAL, BLUE, RED), strict=False)):
        b = ax.barh(x + (j - 0.5) * 0.34, row, 0.3, color=color, label=label)
        ax.bar_label(b, fmt=lambda v: f"{v:.1f}".replace(".", ","), padding=5, fontsize=10, color=color)
    ax.set_yticks(x, labels)
    ax.set_xlim(0, 115)
    ax.set_xticks(range(0, 101, 20))
    ax.set_axisbelow(True)
    ax.grid(axis="x", alpha=0.2)
    ax.invert_yaxis()
    ax.spines[:].set_visible(False)
    ax.legend(loc="upper left", bbox_to_anchor=(0, -0.12), ncol=2, frameon=False)
    ax.set_title(title, loc="left", pad=16, color=BLUE, weight="bold")
    fig.tight_layout()
    fig.savefig(folder / "comparison.png", dpi=145)
    plt.close(fig)


a, pa = bundle(284)
b, pb = bundle(285)
c, pc = bundle(286)
names = ["PH", "S", "M", "F", "J"]
lines = [
    "# Подробные результаты E284",
    "",
    "Счёт до сдвига, доля и медиана задержки относятся к первой заявке. Для нулей приведены отдельные двусторонние 95%-е интервалы Клоппера–Пирсона в масштабе парка. Для приёмки применяется столбец одностороннего верха только по M в основных нулях.",
    "",
    "| Сид | Нуль | Правило | Заявки из 40 000 | E[V] | 95% | Верх при хвосте 0,05/8 |",
    "|---|---|---|---:|---:|---|---:|",
]
for seed, v in a["seeds"].items():
    for k in ("null", "boundary", "stress"):
        for m in names:
            d = v[k][m]
            lines.append(
                f"| {seed} | {k} | {m} | {d['issued']} | {d['EV']:.5f} | {d['ci'][0]:.5f}…{d['ci'][1]:.5f} | {d['upper']:.5f} |"
            )
lines.extend(
    [
        "",
        "Знак «—» в столбце 192 означает, что срок выходит за пределы периода. Последний столбец считает находки с флагом после изменения к моменту заявки.",
        "",
        "| Сид | Изменение | Правило | Рано | В срок 192 | После сдвига из 4000 | Медиана, ч | С новым PH |",
        "|---|---|---|---:|---:|---:|---:|---:|",
    ]
)
for seed, v in a["seeds"].items():
    for k in ("start", "middle", "late", "small"):
        for m in names:
            d = v[k][m]
            lines.append(
                f"| {seed} | {k} | {m} | {d['early']} | {d['by192']} | {d['hits']} | {d['delay']} | {d['with_new_flag']} |".replace(
                    "None", "—"
                )
            )
(pa / "tables.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
bars(
    pa,
    "Удвоение с 361-го часа  ·  доля обнаружений до закрытия, %",
    ["MAE без PH", "Флаг PH и MAE", "Редкий PH и MAE", "Редкий PH"],
    [[100 * v["middle"][m]["hits"] / 4000 for m in ("M", "F", "J", "S")] for v in a["seeds"].values()],
    ["Серия 28401", "Серия 28402"],
)
cases = b["cases"]
lines = [
    "# Циклы с заявкой в E285",
    "",
    "| Компонент | Режим | Правило | Всего | К 30 с | К 60 с | Медиана, с |",
    "|---|---|---|---:|---:|---:|---:|",
]
for label, pack in cases.items():
    for state, stats in pack["groups"].items():
        for m in names:
            d = stats[m]
            lines.append(
                f"| {label} | {state} | {m} | {d['n']} | {d['at30']} | {d['at60']} | {d['median']} |".replace(
                    "None", "—"
                )
            )
(pb / "tables.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
bars(
    pb,
    "Циклы с заявкой к 60-й секунде, %",
    ["Охлаждение · норма", "Охлаждение · 20%", "Охлаждение · 3%", "Насос · норма", "Насос · код 1", "Насос · код 2"],
    [[100 * g[m]["at60"] / g[m]["n"] for pack in cases.values() for g in pack["groups"].values()] for m in ("PH", "F")],
    ["Исходный PH", "Флаг PH и MAE"],
)
fig, axes = plt.subplots(1, 2, figsize=(10, 4.4), sharey=True)
for ax, (year, values) in zip(axes, c["years"].items(), strict=True):
    for i, (m, (lo, hi)) in enumerate(values["hits"].items()):
        color = TEAL if m == "L" else RED if m == "C" else BLUE
        ax.plot([lo, hi], [i, i], color=color, lw=3, marker="|", ms=10)
        ax.text(hi + 0.7, i, f"{lo:.1f}–{hi:.1f}".replace(".", ","), va="center", fontsize=9, color=color)
    ax.set_title(f"{year}   /   {values['used']} разборов", loc="left", weight="bold", color=BLUE)
    ax.set_xlim(14, 53)
    ax.spines[:].set_visible(False)
    ax.grid(axis="x", alpha=0.18)
    ax.set_xticks(range(15, 46, 5))
axes[0].set_yticks(
    range(8),
    [
        "По времени",
        "Скор PH",
        "PH / разброс",
        "Ранг PH",
        "Последние 6 ч",
        "Относительная MAE (L)",
        "L с весом редкости (C)",
        "L без требования PH",
    ],
)
axes[0].invert_yaxis()
fig.supxlabel("Число попаданий с учётом неизвестных исходов", fontsize=11)
fig.tight_layout()
fig.savefig(pc / "comparison.png", dpi=145)
plt.close(fig)

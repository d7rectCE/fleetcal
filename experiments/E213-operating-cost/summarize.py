"""Paired deadline summaries and conditional cost comparisons."""

import io
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations

from evaluate import DEADLINES, LABELS, METHODS, PERIODS, PRIMARY, SITES, deadline_metrics
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.lines import Line2D

PRICES = (0, 36, 72)
SCENARIOS = {"strong": "Сильный", "moderate": "Умеренный"}
COLORS = ("#006b71", "#b33226", "#6e46a2", "#333844", "#9b6811", "#506774")
MARKERS = ("s", "o", "^", "x", "D", "+")
PARETO = ("original_reviews", "stress_reviews", "early", "missed", "penalty_hours", "extra_misses")


def summarize(paths):
    groups = defaultdict(list)
    workload = Counter()
    for row in paths:
        groups[row["site"], row["method"], row["case"]].append(row)
        if row["case"] == "original":
            key = row["site"], row["period"], row["method"]
            workload[key] += row["first_tick"] is not None
    rows = []
    for site in SITES:
        for case in SCENARIOS:
            deadline = DEADLINES[case]
            for method in METHODS:
                original = groups[site, method, "original"]
                stress = groups[site, method, case]
                status = Counter(row["category"] for row in stress)
                pair_status = []
                for plain, changed in zip(original, stress, strict=True):
                    if (plain["period"], plain["address"]) != (changed["period"], changed["address"]):
                        raise AssertionError("Deadline comparison lost its paired address")
                    paired, _ = deadline_metrics(plain["delay_hours"], deadline)
                    pair_status.append((paired == "timely", changed["category"] == "timely"))
                n = len(stress)
                if n != 5 * PERIODS:
                    raise AssertionError("Incomplete deadline denominator")
                rows.append(
                    {
                        "site": site,
                        "case": case,
                        "deadline_hours": deadline,
                        "method": method,
                        "paths": n,
                        "original_reviews": sum(workload[site, t, method] for t in range(1, PERIODS + 1)),
                        "original_early": sum(r["delay_hours"] is not None and r["delay_hours"] <= 0 for r in original),
                        "stress_reviews": n - status["none"],
                        "early": status["early"],
                        "timely": status["timely"],
                        "missed": n - status["timely"],
                        "late": status["late"],
                        "none": status["none"],
                        "paired_original_timely": sum(o for o, _ in pair_status),
                        "new_timely": sum(not o and s for o, s in pair_status),
                        "lost_timely": sum(o and not s for o, s in pair_status),
                        "penalty_hours": sum(row["penalized_hours"] for row in stress),
                        "extra_misses": sum(row["extra_misses"] for row in stress),
                    }
                )
            candidates = rows[-len(METHODS) :]
            for row in candidates:
                row["dominated_by"] = "|".join(other["method"] for other in candidates if dominates(other, row))
                for price in PRICES:
                    row[f"stress_cost_{price}"] = cost(row, price)
                    row[f"original_cost_{price}"] = price * row["original_reviews"]
    return rows, [
        {"site": site, "period": period, "method": method, "original_reviews": workload[site, period, method]}
        for site in SITES
        for period in range(1, PERIODS + 1)
        for method in METHODS
    ]


def dominates(a, b):
    return all(a[key] <= b[key] for key in PARETO) and any(a[key] < b[key] for key in PARETO)


def cost(row, price):
    return row["extra_misses"] + price * row["stress_reviews"]


def minimum(candidates, price):
    best = min(cost(row, price) for row in candidates)
    return "|".join(row["method"] for row in candidates if cost(row, price) == best)


def price_map(rows):
    """Keep exact breakpoints of the lower envelope, including isolated ties."""
    result = []
    for site in SITES:
        for case in SCENARIOS:
            candidates = [row for row in rows if (row["site"], row["case"]) == (site, case)]
            candidates_prices = {Fraction(PRICES[0]), Fraction(PRICES[-1])}
            for a, b in combinations(candidates, 2):
                if a["stress_reviews"] != b["stress_reviews"]:
                    point = Fraction(b["extra_misses"] - a["extra_misses"], a["stress_reviews"] - b["stress_reviews"])
                    if PRICES[0] < point < PRICES[-1] and cost(a, point) == min(cost(row, point) for row in candidates):
                        candidates_prices.add(point)
            points = sorted(candidates_prices)
            for idx, point in enumerate(points):
                result.append(
                    {
                        "site": site,
                        "case": case,
                        "kind": "point",
                        "low": point,
                        "high": point,
                        "minimum": minimum(candidates, point),
                    }
                )
                if idx + 1 < len(points):
                    hi = points[idx + 1]
                    result.append(
                        {
                            "site": site,
                            "case": case,
                            "kind": "open_interval",
                            "low": point,
                            "high": hi,
                            "minimum": minimum(candidates, (point + hi) / 2),
                        }
                    )
    return result


def criteria(rows):
    decision = {}
    for site in SITES:
        base = next(row for row in rows if row["site"] == site and row["method"] == "or")
        primary = {row["case"]: row for row in rows if row["site"] == site and row["method"] == PRIMARY}
        original, raw = primary["strong"]["original_reviews"], base["original_reviews"]
        load_ok = raw > 0 and 2 * original <= raw
        by_stress = {
            name: {
                "timely": row["timely"],
                "denominator": row["paths"],
                "deadline_hours": row["deadline_hours"],
                "deadline_met": row["timely"] * 5 >= row["paths"] * 4,
                "pass": load_ok and row["timely"] * 5 >= row["paths"] * 4,
            }
            for name, row in primary.items()
        }
        decision[site] = {
            "raw_or": raw,
            "primary_reviews": original,
            "load_met": load_ok,
            "stress": by_stress,
            "pass": all(item["pass"] for item in by_stress.values()),
        }
    return decision


def chart(rows):
    fig = Figure(figsize=(15, 7.6), layout="constrained", facecolor="white")
    axes = fig.subplots(2, 4)
    fig.suptitle("E213 · Нагрузка, сроки и условная цена на двух ветропарках", fontsize=16)
    for row_index, site in enumerate(SITES):
        for column_index, case in enumerate(SCENARIOS):
            left, right = axes[row_index, 2 * column_index : 2 * column_index + 2]
            candidates = [row for row in rows if row["site"] == site and row["case"] == case]
            raw = next(row for row in candidates if row["method"] == "or")["original_reviews"]
            left.fill_between([0, raw / 2], 80, 104, color="#ebf5ed", zorder=0)
            for row, color, marker in reversed(list(zip(candidates, COLORS, MARKERS, strict=True))):
                is_primary = row["method"] == PRIMARY
                left.scatter(
                    row["original_reviews"],
                    row["timely"] / row["paths"] * 100,
                    marker=marker,
                    color=color,
                    s=79 if is_primary else 53,
                    zorder=4 if is_primary else 3,
                )
                right.plot(
                    [0, 72],
                    [cost(row, 0), cost(row, 72)],
                    color=color,
                    linewidth=2.3 if is_primary else 1.35,
                    zorder=3 if is_primary else 2,
                )
                right.scatter(36, cost(row, 36), marker=marker, color=color, s=35, zorder=4 if is_primary else 3)
            left.set(
                title=f"{site} · {SCENARIOS[case].lower()} · {DEADLINES[case]} ч",
                xlabel="Исходные разборы за 8 периодов",
                ylabel="Своевременно, %",
                xlim=(-1, 42),
                ylim=(-3, 104),
                xticks=(0, 10, 20, 30, 40),
                yticks=(0, 20, 40, 60, 80, 100),
            )
            right.set(
                title=f"{site} · {SCENARIOS[case].lower()} · цена",
                xlabel="Цена разбора, промахи",
                ylabel="Условные издержки, промахи",
                xlim=(-1, 73),
                xticks=(0, 18, 36, 54, 72),
            )
            right.axvline(36, color="#b0b7bc", linestyle=":", linewidth=1)
            for ax in (left, right):
                ax.grid(axis="y", alpha=0.2)
                ax.spines[["right", "top"]].set_visible(False)
                ax.tick_params(labelsize=9)
    handles = [
        Line2D([0], [0], color=c, marker=m, label=LABELS[method])
        for method, c, m in zip(METHODS, COLORS, MARKERS, strict=True)
    ]
    fig.legend(handles=handles, loc="outside lower center", ncols=len(handles), frameon=False)
    stream = io.BytesIO()
    FigureCanvasAgg(fig).print_png(stream)
    return stream.getvalue()


def policy_label(methods):
    return ", ".join(LABELS[method] for method in methods.split("|"))


def sites_label(sites):
    return ", ".join(sites) if sites else "ни один парк"


def report(rows, workload, price, metadata, pilot):
    decision = criteria(rows)
    strong = sites_label([site for site in SITES if decision[site]["stress"]["strong"]["pass"]])
    moderate = sites_label([site for site in SITES if decision[site]["stress"]["moderate"]["pass"]])
    both = sites_label([site for site in SITES if decision[site]["pass"]])
    lines = [
        "# E213. Цена разбора на следующих восьми периодах двух ветропарков",
        "",
        f"**Сильный стресс, 192 ч.** Парки, прошедшие оба условия — {strong}.",
        "",
        f"**Умеренный стресс, 576 ч.** Парки, прошедшие оба условия — {moderate}.",
        "",
        (
            f"Парки, прошедшие два срока и условие нагрузки — {both}. "
            f"Двухпарковый ориентир **{'выполнен' if all(x['pass'] for x in decision.values()) else 'не выполнен'}**."
        ),
        "",
        "| Парк | Исходные разборы OR → δ=0,05 | Сокращение ≥50% | Сильный к 192 ч | Умеренный к 576 ч | Все условия |",
        "|---|---:|:---:|---:|---:|:---:|",
    ]

    def yes(value):
        return "да" if value else "нет"

    def deadline_cell(row):
        return f"{row['timely']}/{row['denominator']} ({yes(row['deadline_met'])})"

    for site, row in decision.items():
        lines.append(
            f"| {site} | {row['raw_or']} → {row['primary_reviews']} | {yes(row['load_met'])} | "
            f"{deadline_cell(row['stress']['strong'])} | {deadline_cell(row['stress']['moderate'])} | "
            f"{yes(row['pass'])} |"
        )
    lines += [
        "",
        "![Нагрузка, сроки и условные издержки](comparison.png)",
        "",
        (
            "Зелёный участок показывает одновременное выполнение цели по исходной нагрузке и сроку. "
            "Линии справа меняют цену разбора при фиксированных политиках. Отметки стоят при цене 36."
        ),
        "",
        "## Данные и исходная нагрузка",
        "",
        (
            "По пять адресов на парк, каждый блок содержит 720 совместных фактов. Времена номинального закрытия в UTC. "
            "Даты и доли единиц по периодам и адресные пороги сохранены во [входном манифесте](../results/input.json)."
        ),
        "",
        "| Парк | Последний факт E210 | Первый факт E213 | Последний факт E213 | Исключено часов внутри блоков |",
        "|---|---|---|---|---:|",
    ]
    for site, meta in metadata.items():
        periods = meta["periods"]
        lines.append(
            f"| {site} | {meta['e210_last_fact']} | {periods[0]['first_fact']} | {periods[-1]['close']} | "
            f"{sum(p['missing_hours'] for p in periods)} |"
        )
    lines += [
        "",
        "Первые разборы по всем восьми исходным блокам. В каждой ячейке сумма, среднее за период и число ранних заявок.",
        "",
        "| Парк | " + " | ".join(LABELS.values()) + " |",
        "|---|" + "---:|" * len(METHODS),
    ]
    for site in SITES:
        cells = []
        for method in METHODS:
            reviews = sum(r["original_reviews"] for r in workload if r["site"] == site and r["method"] == method)
            early = next(r["original_early"] for r in rows if r["site"] == site and r["method"] == method)
            cells.append(f"{reviews} ({reviews / PERIODS:.2f}, ранних {early})")
        lines.append(f"| {site} | " + " | ".join(cells) + " |")
    lines += [
        "",
        "## Сроки и цена",
        "",
        (
            "У каждой строки 40 адресо-периодов. Пропуски включают ранние, поздние и отсутствующие заявки. "
            "Ранний выпуск занимает слот. Средняя штрафованная задержка учитывает все 40 путей. "
            "Новые и потерянные — изменения своевременности относительно парного исходного пути."
        ),
        "",
        (
            "Издержки складывают цену всех фактически выпущенных стрессовых разборов и наблюдаемые добавленные "
            "промахи до своевременной реакции включительно либо до срока + 1 ч. Для ранней заявки предотвращение "
            "стресса не засчитывается. Полное устранение избытка со следующего факта — условие модели цены. "
            "На исходном пути условная цена равна числу разборов, умноженному на цену одного. "
            "Показатели стрессов относятся к отдельным сценариям с неизвестной частотой."
        ),
    ]
    for case, name in SCENARIOS.items():
        lines += [
            "",
            f"### {name} стресс · {DEADLINES[case]} ч",
            "",
            "| Парк | Политика | Стрессовые разборы | Ранние | В срок | Пропуски (поздно / нет) | Новые / потерянные | Штраф, ч | Добавленные промахи | Цена 0 / 36 / 72 |",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
        for row in (r for r in rows if r["case"] == case):
            costs = " / ".join(str(row[f"stress_cost_{p}"]) for p in PRICES)
            lines.append(
                f"| {row['site']} | {LABELS[row['method']]} | {row['stress_reviews']} | {row['early']} | "
                f"{row['timely']}/40 | {row['missed']} ({row['late']} / {row['none']}) | "
                f"{row['new_timely']} / {row['lost_timely']} | {row['penalty_hours'] / row['paths']:.2f} | "
                f"{row['extra_misses']} | {costs} |"
            )
        lines += ["", "| Парк | Парето | Минимальная цена при c=36 | Интервалы минимума на 0–72 |", "|---|---|---|---|"]
        for site in SITES:
            candidates = [r for r in rows if (r["site"], r["case"]) == (site, case)]
            frontier = ", ".join(LABELS[r["method"]] for r in candidates if not r["dominated_by"])
            portions = []
            for entry in (r for r in price if (r["site"], r["case"]) == (site, case)):
                label = f"({entry['low']}, {entry['high']})" if entry["kind"] == "open_interval" else str(entry["low"])
                portions.append(f"{label} → {policy_label(entry['minimum'])}")
            lines.append(f"| {site} | {frontier} | {policy_label(minimum(candidates, 36))} | {'<br>'.join(portions)} |")
    conclusion = (
        "Основной допуск остаётся кандидатом для проверки на размеченных данных по обоим срокам."
        if all(x["pass"] for x in decision.values())
        else "Основной допуск не проходит общий критерий на двух парках. Локальные результаты ограничены указанным "
        "парком, силой ухудшения и сроком. Вторичные политики остаются описательными сравнениями."
    )
    lines += [
        "",
        (
            "Парето учитывает исходные и стрессовые разборы, ранние выпуски, пропуски срока, "
            "штрафованные часы и добавленные промахи. [Детальная сводка](summary.csv) · "
            "[Цена по интервалам](price-map.csv) · [Нагрузка по периодам](workload.csv)."
        ),
        "",
        "## Границы и воспроизведение",
        "",
        conclusion,
        "",
        (
            "Две панели из того же архива 2022 г. имеют общую для своей хронологии опору. Наблюдаемые первые "
            "разборы представляют нагрузку воспроизведения. Фактический E[V] на размеченном нуле неизвестен. "
            "Средняя и три допуска имеют общий номинал с независимым учётом прошлых выпусков по политикам. "
            "У сырого OR и планового разбора статистической квоты нет. Проценты отражают данные этого опыта. "
            "Сравнение чувствительности при равном фактическом уровне, реакция на физические отказы и "
            "измеренная экономия предприятия остаются открытыми."
        ),
        "",
        (
            f"Пилот прошёл контроль переходов, известный сдвиг и модельный нуль на сидах "
            f"{', '.join(str(item['seed']) for item in pilot['null'])}. Интервалы модельного E[V] сохранены "
            "в [пилоте](../results/pilot.json). По редкому уровню точность ограничена размером пилота. "
            "Отклонений от протокола расчёта не было. Пересчёт и проверка байтов описаны в [протоколе](../README.md)."
        ),
        "",
    ]
    return "\n".join(lines).encode("utf-8")

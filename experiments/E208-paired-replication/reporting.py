"""Render the E208 measurements and simultaneous decisions."""

import io

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUTCOMES = {"confirmed": "подтверждена", "rejected": "опровергнута", "inconclusive": "не определена"}
LEVEL = {"confirmed": "пройден", "rejected": "нарушен", "inconclusive": "не определён"}
LABELS = {"identical": "+0,10 · d=0 · 192 ч", "two_pct": "+0,10 · d=0,01 · 192 ч", "small": "+0,05 · d=0 · 576 ч"}
METHOD_NAMES = {"standalone": "Самостоятельный", "PH+192": "PH+192"}


def make_report(summary, cases, methods):
    series = summary["series"]
    joint = summary["joint"]
    k = summary["config"]["K"]
    lines = [
        "# E208. Независимый досчёт парного контроля E206",
        "",
        "[Протокол и команды](../README.md) · [Сводка](../results/summary.json) · [SHA-256 и столбцы](../results/status.json) · [Отчёт E206](../../E206-paired-control/report/REPORT.md)",
        "",
        f"Контроль уровня **{LEVEL[joint['level_status']]}**. Наибольшая совместная верхняя граница E[V] по шести ячейкам равна {joint['max_fleet_upper']:.5f} при бюджете 0,05. У самостоятельной проверки и PH+192 общий критерий уровня по вложению событий. Статус мощности приведён отдельно для каждого режима и срока.",
        "",
        "Два новых сида, по 400 000 путей на нуль и 8000 на альтернативу в каждом. Хвост односторонней границы Клоппера–Пирсона 0,05/18 для каждого направления. В семейство входят шесть ячеек уровня и 12 ячеек мощности. По сидам сохраняются раздельные оценки, приёмка требует соблюдения границ одновременно.",
        "",
        "## Ложные заявки за 720 ч",
        "",
        "E[V]=100p, где p — вероятность хотя бы одной ложной заявки на адрес. Для PH+192 верхняя граница переносится по вложению. На каждом нуле знаменатель равен 400 000.",
        "",
        "| Сид | Нуль | Ложные заявки | E[V], оценка | Нижняя | Верхняя |",
        "|---:|---|---:|---:|---:|---:|",
    ]
    for seed, scenarios in series.items():
        for _, name, _, _, deadline in cases:
            if deadline is None:
                row = scenarios[name]["methods"]["standalone"]
                cp = row["probability"]
                lines.append(
                    f"| {seed} | {name} | {row['false_alerts']} | {k * cp['estimate']:.5f} | {k * cp['lower']:.5f} | {k * cp['upper']:.5f} |"
                )
    lines += [
        "",
        "## Попадания к заданному сроку",
        "",
        "Сдвиг начинается на 145-м часу. Попадания делятся на все 8000 путей на сид. В колонке совместной цели учтены мощность не менее 80% на каждом сиде и контроль уровня на всех трёх нулях.",
        "",
        "| Сдвиг · d · срок | Режим | Сид | Попадания | Мощность | Нижняя | Верхняя | Совместная цель по двум сидам |",
        "|---|---|---:|---:|---:|---:|---:|---|",
    ]
    for _, name, _, _, deadline in cases:
        if deadline is None:
            continue
        for method in methods:
            decision = OUTCOMES[joint["alternatives"][name][method]["joint_status"]]
            for seed, scenarios in series.items():
                row = scenarios[name]["methods"][method]
                cp = row["power"]
                hits = row["horizons"][str(deadline)]["timely"]
                lines.append(
                    f"| {LABELS[name]} | {METHOD_NAMES[method]} | {seed} | {hits} | {cp['estimate']:.2%} | {cp['lower']:.2%} | {cp['upper']:.2%} | {decision} |"
                )
    lines += [
        "",
        "![Оценки уровня и мощности по обоим сидам с односторонними границами](replication.png)",
        "",
        "## Первые выпуски и задержка со штрафом",
        "",
        "Ранний выпуск предшествует часу 145. Поздний выпуск происходит после заданного срока, но до конца горизонта включительно. Каждый путь относится к одной из четырёх категорий: ранний, вовремя, поздний, без выпуска. При попадании считаем часы от сдвига до выпуска включительно, за любой другой исход начисляем полный срок. Дополнительные сроки 96, 192 и 576 ч записаны в сводке.",
        "",
        "| Сдвиг · d · срок | Режим | Сид | Рано | Вовремя | Поздно | Без выпуска | Средняя задержка со штрафом, ч |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for _, name, _, _, deadline in cases:
        if deadline is None:
            continue
        for method in methods:
            for seed, scenarios in series.items():
                row = scenarios[name]["methods"][method]
                at_deadline = row["horizons"][str(deadline)]
                hits = at_deadline["timely"]
                late = at_deadline["after_deadline"]
                lines.append(
                    f"| {LABELS[name]} | {METHOD_NAMES[method]} | {seed} | {row['early']} | {hits} | {late} | {row['no_release']} | {at_deadline['penalized_delay']:.2f} |"
                )
    checked = sum(len(row["control_path_indices"]) for scenarios in series.values() for row in scenarios.values())
    lines += [
        "",
        "## Воспроизводимость",
        "",
        f"В пилоте проверены 18 путей на трёх условиях, генератор сверен с E206 на 24 путях с общими равномерными числами. Три искусственных пути проверяют выпуск на нулевой разности при новом флаге и обе стороны границы ожидания 192 ч. В полном прогоне через `PairedMonitor` сверены {checked} контрольных путей на всех 720 тактах, включая пути с заявками. На контрольных альтернативах флаги сверены с River. На всех альтернативах проверено вложение по часам первых заявок. Числа в таблицах построены из массивов первых выпусков. Зафиксированные файлы повторно проверяются по SHA-256 и побайтово пересчитываются командой `--verify`.",
        "",
        "Отклонений от протокола нет.",
        "",
        "## Ограничения выводов",
        "",
        "Нулевой результат касается трёх полных синтетических нулей при фиксированном горизонте. Ожидаемое число заявок относится к одному 720-часовому периоду и адресам, чьи нулевые законы соответствуют проверенным. Статистика не устанавливает уровень при обновлении контрольной модели, пропусках или повторном использовании бюджета.",
        "",
        "Фактические уровни двух режимов не выровнены. Сроки и задержки описывают рабочие точки при одной номинальной квоте. Парная разность требует двух прогнозов на один факт, сделанных до получения ответа. Общее ухудшение их качества может оставаться невидимым. Для реального парка нужна собственная проверка условий. Ориентиры и альтернативные методы остаются в [E206](../../E206-paired-control/report/REPORT.md).",
        "",
    ]
    return "\n".join(lines).encode("utf-8")


def make_figure(summary, cases, methods):
    series = summary["series"]
    cfg = summary["config"]
    nulls = [name for _, name, _, _, deadline in cases if deadline is None]
    alternatives = [(name, method) for _, name, _, _, h in cases if h is not None for method in methods]
    fig, (left, right) = plt.subplots(1, 2, figsize=(12, 4.7), gridspec_kw={"width_ratios": (1, 1.15)})
    fig.subplots_adjust(left=0.1, right=0.975, bottom=0.23, top=0.83, wspace=0.95)
    fig.suptitle("E208 · Ложные заявки и мощность по каждому сиду", fontsize=16, y=0.97)
    colors = ("#135675", "#a65a25")
    markers = ("o", "s")

    def draw(axis, labels, points, keys, target, xlabel, title):
        axis.set_axisbelow(True)
        axis.grid(axis="x", color="#dce4e7")
        axis.axvline(target, color="#444b52", linestyle="--", linewidth=1)
        for spine in ("top", "right", "left"):
            axis.spines[spine].set_visible(False)
        axis.tick_params(axis="y", length=0)
        for idx, (seed, scenarios) in enumerate(series.items()):
            for row, key in enumerate(keys):
                cp = points(scenarios, key)
                axis.errorbar(
                    cp["estimate"],
                    row + (-0.12 if idx == 0 else 0.12),
                    xerr=[[cp["estimate"] - cp["lower"]], [cp["upper"] - cp["estimate"]]],
                    fmt=markers[idx],
                    color=colors[idx],
                    markersize=4,
                    capsize=3,
                    label=seed if row == 0 else None,
                )
        axis.set_yticks(range(len(labels)), labels)
        axis.set_ylim(len(labels) - 0.45, -0.55)
        axis.set_xlabel(xlabel)
        axis.set_title(title, fontsize=11)

    def fleet_prob(scenarios, name):
        info = scenarios[name]["methods"]["standalone"]["probability"]
        return {key: value * cfg["K"] for key, value in info.items()}

    def timely_prob(scenarios, key):
        name, method = key
        return scenarios[name]["methods"][method]["power"]

    draw(left, nulls, fleet_prob, nulls, cfg["K"] * cfg["q"], "E[V] за 720 ч", "Самостоятельный режим на нулях")
    draw(
        right,
        [f"{LABELS[name]}\n{METHOD_NAMES[method]}" for name, method in alternatives],
        timely_prob,
        alternatives,
        cfg["power_target"],
        "Доля своевременных первых заявок",
        "Мощность к заданному сроку",
    )
    right.set_xlim(0.35, 1.02)
    right.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(xmax=1, decimals=0))
    handles, labels = left.get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", bbox_to_anchor=(0.5, 0.03), ncol=2, frameon=False)
    stream = io.BytesIO()
    fig.savefig(stream, format="png", dpi=140, facecolor="white")
    plt.close(fig)
    return stream.getvalue()

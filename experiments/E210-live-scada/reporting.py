"""Pair first decisions, score deadlines and build the E210 report."""

import io
from collections import defaultdict

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from replay import CASES, DEADLINES, MATCHED, METHODS, RAW, SITES

LABEL = {
    "adwin": "ADWIN",
    "ddm": "DDM",
    "ph": "PH",
    "or": "River OR",
    "flags+0": "Флаг",
    "flags+96": "Флаг +96",
    "standalone": "Без флага",
    "mean": "Среднее",
    "scheduled": "По графику",
    "gate+0": "Маска 0",
    "gate+96": "Маска 96",
    "gate+96/window": "Маска 96 и окно",
}


def timely(delay, deadline):
    return delay is not None and 0 < delay <= deadline


def scores(paths):
    pairs = defaultdict(dict)
    for row in paths:
        pairs[row["site"], row["method"]][row["case"], row["period"], row["address"]] = row
    result = []
    workload = []
    for site in SITES:
        for case in CASES:
            for method in (*METHODS, *MATCHED):
                group = pairs[site, method]
                current = [r for (c, _, _), r in group.items() if c == case]
                previous = [group["original", r["period"], r["address"]] for r in current]
                delays = [r["delay_hours"] for r in current]
                original = [r["delay_hours"] for r in previous]
                early = sum(d is not None and d <= 0 for d in delays)
                n = len(current)
                releases = sum(x is not None for x in delays)
                observed = sum(row["flags_total"] for row in current) if method in RAW else None
                workload.append(
                    {
                        "site": site,
                        "case": case,
                        "method": method,
                        "n": n,
                        "raw_flags": observed,
                        "raw_flags_early": sum(row["flags_before_onset"] for row in current) if method in RAW else None,
                        "first_reviews": releases,
                        "reviews_per_fleet_period": releases / len({r["period"] for r in current}),
                        "addresses_with_post_flag": sum(r["first_post_flag_tick"] is not None for r in current)
                        if method in RAW
                        else None,
                    }
                )
                for deadline in DEADLINES:
                    hits = [timely(d, deadline) for d in delays]
                    baseline = [timely(d, deadline) for d in original]
                    paired = list(zip(hits, baseline, strict=True))
                    both_early = sum(
                        d is not None and d <= 0 and base is not None and base <= 0
                        for d, base in zip(delays, original, strict=True)
                    )
                    penalty = sum(d if hit else deadline + 1 for d, hit in zip(delays, hits, strict=True))
                    result.append(
                        {
                            "site": site,
                            "case": case,
                            "method": method,
                            "deadline_hours": deadline,
                            "n": n,
                            "timely": sum(hits),
                            "original_timely": sum(baseline),
                            "new": sum(hit and not base for hit, base in paired),
                            "lost": sum(base and not hit for hit, base in paired),
                            "max_new": n - sum(baseline) - both_early,
                            "early": early,
                            "both_early": both_early,
                            "late": sum(d is not None and d > deadline for d in delays),
                            "missing": n - releases,
                            "penalized_mean_hours": penalty / n,
                            "reviews": releases,
                            "scenario_cost_units": releases + penalty / 24,
                        }
                    )
    return result, workload


def chart(summary, workload):
    summary = {(r["site"], r["case"], r["method"], r["deadline_hours"]): r for r in summary}
    workload = {(r["site"], r["case"], r["method"]): r for r in workload}
    colors = ("#89929a", "#72828a", "#556c73", "#3f5660", "#ac681e", "#c74c0f", "#157a6e", "#456dc1", "#625673")
    fig, grid = plt.subplots(2, 2, figsize=(11, 8), layout="constrained")
    for i, site in enumerate(SITES):
        ax = grid[0, i]
        raw = [workload[site, "original", method]["raw_flags"] for method in RAW]
        first = [workload[site, "original", method]["first_reviews"] for method in METHODS]
        ax.barh(range(len(raw)), raw, color="#e2e7e8", label="Все сырые флаги")
        ax.barh(range(len(first)), first, color=colors, label="Первые разборы")
        ax.set_yticks(range(len(METHODS)), [LABEL[m] for m in METHODS])
        ax.invert_yaxis()
        ax.set_title(f"{site} · исходный фон")
        ax.set_xlabel("События за два периода")
        ax.legend(loc="lower right", frameon=False, fontsize=8)
        ax = grid[1, i]
        for n, (case, deadline, label) in enumerate(
            (("moderate", 576, "Умеренная, 576 ч"), ("strong", 192, "Сильная, 192 ч"))
        ):
            ratio = [
                summary[site, case, m, deadline]["timely"] / summary[site, case, m, deadline]["n"] for m in METHODS
            ]
            ax.scatter(
                ratio,
                [j + (n - 0.5) * 0.23 for j in range(len(ratio))],
                c=colors,
                marker=("o", "D")[n],
                s=40,
                label=label,
            )
        ax.set_yticks(range(len(METHODS)), [LABEL[m] for m in METHODS])
        ax.invert_yaxis()
        ax.axvline(0.8, color="#888888", linestyle="--", linewidth=1)
        ax.set_xlim(-0.04, 1.04)
        ax.set_xlabel("Доля своевременных первых разборов")
        ax.set_title(f"{site} · все адресо-периоды")
    handles, labels = grid[1, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncols=2, frameon=False, fontsize=9)
    fig.suptitle("E210 · бинарная ошибка замороженного часового прогноза", fontsize=15)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=145)
    plt.close(fig)
    return buf.getvalue()


def report(summary, workload, metadata, pilot):
    s = {(r["site"], r["case"], r["method"], r["deadline_hours"]): r for r in summary}
    w = {(r["site"], r["case"], r["method"]): r for r in workload}
    checks = []
    primary_cases = (("moderate", 576, "Умеренная, 576 ч"), ("strong", 192, "Сильная, 192 ч"))
    for site in SITES:
        flag = w[site, "original", "flags+96"]["first_reviews"]
        raw = w[site, "original", "or"]["first_reviews"]
        checks.append((site, "Исходная нагрузка", f"{raw} → {flag}", raw > 0 and 2 * flag <= raw))
        for case, deadline, label in primary_cases:
            primary = s[site, case, "flags+96", deadline]
            standalone = s[site, case, "standalone", deadline]
            text = f"{primary['timely']}/{primary['n']}, новых {primary['new']}"
            success = 5 * primary["timely"] >= 4 * primary["n"] and primary["new"] > 0
            checks.append((site, f"{label} · срок", text, success))
            difference = primary["penalized_mean_hours"] - standalone["penalized_mean_hours"]
            checks.append((site, f"{label} · задержка ≤ +24 ч", f"{difference:+.1f} ч", difference <= 24))
    if all(row[3] for row in checks):
        verdict = "Первичный архивный критерий выполнен на обоих парках."
        conclusion = "Сохраняем flags+96 для проверки на новой хронологии с журналом доставки фактов."
    else:
        verdict = "Режим flags+96 не прошёл первичный архивный критерий."
        conclusion = "Эти панели не обосновывают перенос flags+96 по заданному критерию."
    out = [
        "# E210. Первая заявка по бинарной ошибке прогноза в двух ветропарках",
        "",
        f"**{verdict}** {conclusion}",
        "",
        (
            "[Протокол](../README.md) · [Манифест](../results/status.json) · [Паспорт данных](../results/input.json) · "
            "[Все сравнения](summary.csv) · [Нагрузка](workload.csv) · [Адресные пути](../results/paths.csv) · "
            "[Флаги и p](../results/decisions.csv.gz) · [Пилот](../results/pilot.json)"
        ),
        "",
        "| Парк | Зарегистрированное требование | Наблюдение | Выполнено |",
        "|---|---|---:|:---:|",
        *[f"| {site} | {name} | {value} | {'да' if passed else 'нет'} |" for site, name, value, passed in checks],
        "",
        "![Нагрузка и своевременность на двух парках](comparison.png)",
        "",
        "## Откуда берутся факты и пороги",
        "",
        (
            "Коэффициенты часового прогноза обучены на 2019 г. Квантили бинаризации и прибавки получены на общих "
            "фактах 2020 г. Далее использованы 720 фактов опоры из 2021 г. и два блока 2022 г. по 720 фактов на "
            "каждый из пяти адресов. Даты ниже — номинальные времена закрытия часов UTC."
        ),
        "",
        "| Парк | Роль | Первый факт | Последний факт | Факты | Пропущено часов внутри |",
        "|---|---|---|---|---:|---:|",
    ]
    for site, meta in metadata.items():
        for role, name in (("fit", "Fit"), ("reference", "Опора")):
            row = meta[role]
            out.append(
                f"| {site} | {name} | {row['first_fact']} | {row['last_fact']} | {row['facts']} | "
                f"{row.get('missing_hours', '—')} |"
            )
        for row in meta["periods"]:
            out.append(
                f"| {site} | Период {row['period']} | {row['first_fact']} | {row['close']} | "
                f"{row['facts']} | {row['missing_hours']} |"
            )
    out.extend(
        [
            "",
            (
                "Прибавки заданы в процентных пунктах номинальной мощности (п.п.). Доли единиц вычислены только "
                "по фактам после границы вмешательства. Начало вмешательства — открытие периода + 144 календарных часов."
            ),
            "",
            "| Парк | Умеренная, п.п. | Сильная, п.п. | После начала без прибавки | С умеренной | С сильной |",
            "|---|---:|---:|---:|---:|---:|",
        ]
    )
    for site, meta in metadata.items():
        amplitudes = []
        for key in ("moderate_pu", "strong_pu"):
            values = [a[key] * 100 for a in meta["addresses"]]
            amplitudes.append(f"{min(values):.2f}–{max(values):.2f}")
        facts = [row["facts"] + 1 - row["first_affected_tick"] for row in meta["periods"]]
        rates = [
            sum(row["post_rate"][case] * n for row, n in zip(meta["periods"], facts, strict=True)) / sum(facts)
            for case in CASES
        ]
        out.append(f"| {site} | {' | '.join(amplitudes)} | {' | '.join(f'{rate:.1%}' for rate in rates)} |")
    out.extend(
        [
            "",
            "## Сырые флаги и первые разборы",
            "",
            (
                "«Флаги» — количество всех сработавших нативных детекторов каждого вида. У OR один такт с несколькими "
                "флагами считается один раз. «Разборы» — первый выпуск правила по адресу и периоду. Исходная нагрузка "
                "измеряется всеми выпусками R на парк за период. Без разметки нулевого режима архив не оценивает E[V]."
            ),
            "",
            "| Парк | Метод | Исходные флаги | Исходные разборы R | R за период | Разборы с умеренной / сильной |",
            "|---|---|---:|---:|---:|---:|",
        ]
    )
    for site in SITES:
        for method in METHODS:
            base = w[site, "original", method]
            raw = base["raw_flags"] if method in RAW else "—"
            out.append(
                f"| {site} | {LABEL[method]} | {raw} | {base['first_reviews']} | "
                f"{base['reviews_per_fleet_period']:.2f} | {w[site, 'moderate', method]['first_reviews']} / "
                f"{w[site, 'strong', method]['first_reviews']} |"
            )
    out.extend(
        [
            "",
            "## Первое решение после вмешательства",
            "",
            (
                "Задержка усреднена по всем десяти адресо-периодам. Методы сравниваются при общей номинальной квоте "
                "0,05 для трёх вариантов LiveFleet и теста средней. У River штатные пороги, у планового разбора "
                "фиксированный график. Фактическое выравнивание уровня на архиве невозможно."
            ),
            "",
            "| Парк | Прибавка и срок | Метод | В срок | Новые / потерянные | Предел новых | Ранние / поздние / без заявки | Задержка, ч | Цена, ед. |",
            "|---|---|---|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for site in SITES:
        for case, deadline, label in primary_cases:
            for method in METHODS:
                row = s[site, case, method, deadline]
                out.append(
                    f"| {site} | {label} | {LABEL[method]} | {row['timely']}/{row['n']} | {row['new']} / {row['lost']} | "
                    f"{row['max_new']} | {row['early']} / {row['late']} / {row['missing']} | "
                    f"{row['penalized_mean_hours']:.1f} | {row['scenario_cost_units']:.1f} |"
                )
    out.extend(
        [
            "",
            (
                "В цену входит один условный балл за каждый разбор плюс один балл за сутки штрафованной задержки "
                "по всем целям. Плановый разбор делается на закрытии каждого блока, его влияние на будущие прогнозы "
                "и деньги не оцениваются. В числах новых решений учитывается возможное изменение порога второго "
                "периода из-за заявок первого. Ранний выпуск в обоих сценариях вместе с исходно своевременным "
                "уменьшает потолок новых решений. [E205](../../E205-greece-transfer/report/REPORT.md)"
            ),
            "",
            "## Вклад флага при зафиксированных порогах",
            "",
            (
                "Локальные пороги берём из фактической траектории «Без флага» отдельно для каждого сценария "
                "и периода. Маски 0 и 96 меняют только допуск. Добавление окна меняет p на тактах ожидания. "
                "Последняя колонка возвращает собственные пороги flags+96. В ячейках — своевременные разборы "
                "на внесённом сдвиге либо все разборы на исходном фоне."
            ),
            "",
            "| Парк | Поток, срок | Без флага | Маска 0 | Маска 96 | Маска 96 и окно | Собственные пороги +96 |",
            "|---|---|---:|---:|---:|---:|---:|",
        ]
    )
    for site in SITES:
        methods = ("standalone", *MATCHED, "flags+96")
        baseline = " | ".join(str(w[site, "original", m]["first_reviews"]) for m in methods)
        out.append(f"| {site} | Исходный | {baseline} |")
        for case, deadline, label in primary_cases:
            counts = " | ".join(str(s[site, case, m, deadline]["timely"]) for m in methods)
            out.append(f"| {site} | {label} | {counts} |")
    for site in SITES:
        gate = w[site, "original", "gate+0"]["first_reviews"]
        standalone = w[site, "original", "standalone"]["first_reviews"]
        follow = w[site, "original", "gate+96"]["first_reviews"]
        values = [s[site, case, "gate+0", deadline] for case, deadline, _ in primary_cases]
        delays = [
            s[site, case, "gate+96/window", deadline]["penalized_mean_hours"]
            - s[site, case, "gate+96", deadline]["penalized_mean_hours"]
            for case, deadline, _ in primary_cases
        ]
        out.extend(
            [
                "",
                (
                    f"{site}. При общей последовательности квот без флага было {standalone} исходных разборов, "
                    f"с немедленным допуском {gate}, с ожиданием {follow}. Немедленный допуск дал "
                    f"{values[0]['timely']}/{values[0]['n']} и {values[1]['timely']}/{values[1]['n']} своевременных "
                    "первых разборов в двух первичных проверках. Включение последнего флага в окно изменило "
                    f"среднюю штрафованную задержку на {delays[0]:+.1f} и {delays[1]:+.1f} ч соответственно."
                ),
            ]
        )
    out.extend(
        [
            "",
            "## Воспроизводимость и границы результата",
            "",
            (
                f"В каждой из двух независимых пилотных когорт Bernoulli по {pilot['null'][0]['families']} семейств. "
                "Верхние точные 95% границы для вероятности хотя бы одной заявки "
                "сохранены с числами событий в файле пилота. Синтетический пилот проверяет цепочку вычислений "
                "при известном нуле, объём недостаточен для приёмки редкого уровня. На архивном прогоне прямой "
                "вызов River сверяется с каждым флагом LiveFleet. Проверяются одинаковые p на каждом флаге, "
                "сетка последующих окон, права выдачи, локальная квота и переходы между периодами. Флаговые p и "
                "выданные решения сохранены в журнале, в том числе когда в одном такте сработало несколько детекторов."
            ),
            "",
            (
                "Второй парковый период нужен для проверки переноса числа заявок в квоту. Два периода с общей "
                "опорой дают описание фиксированного архива. Здесь нет разметки условного нулевого риска, измеренных "
                "времён доставки фактов и причинного эффекта переобучения. Возможную проверку новых находок E205 "
                "следует проводить на другой хронологии с заранее зафиксированными сроком, шкалой и учётом раннего "
                "занятия адресного слота."
            ),
            "",
            (
                "Научные правила зафиксированы до пилота. Уточнение про включение последнего флага в окно ожидания "
                "и оценку влияния этого ограничения внесено до расчётов. Команды для повторения и сверки SHA-256 "
                "записаны в [протоколе](../README.md)."
            ),
            "",
        ]
    )
    return "\n".join(out).encode("utf-8")

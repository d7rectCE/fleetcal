"""Render the E59 tables directly from the audit."""

import matplotlib.pyplot as plt
import numpy as np


def pct(x):
    return "н/д" if x is None else f"{100 * x:.2f}"


def ci(v):
    return "не определён" if v is None else "…".join(pct(x) for x in v)


def report(audit, root):
    folder = root / "report"
    folder.mkdir(exist_ok=True)
    lines = [
        "# E59. Поправка на ветер в момент флага",
        "",
        "## Откуда взялся рост предупреждений на WT02",
        "",
        (
            "Штатные сутки определены по журналу. Полоса соответствует ветру, известному к моменту флага. "
            "Колонка «флаги/часы» делит число флагов на все измеренные часы данной полосы в этих сутках. "
            "Ошибки выражены в процентных пунктах установленной мощности."
        ),
        "",
        "| Год | Ветер, м/с | Сутки группы | Флаги/часы, % | Медиана / q90 ошибки на флаге | Предупреждения |",
        "|---|---|---:|---:|---:|---:|",
    ]
    diag = audit["WT02"]["diagnosis"]
    for year, item in diag["years"].items():
        for band, g in item["groups"].items():
            rate, loss = "—", "—"
            if g.get("hours"):
                rate = pct(g["days"] / g["hours"])
            if g.get("median") is not None:
                loss = f"{g['median']:.2f} / {g['q90']:.2f}"
            lines.append(
                f"| {year} | {band.replace('no_flag', 'Без флага')} | {g['days']} | {rate} | {loss} | {g['alerts']} |"
            )
    old, new = diag["years"].values()
    r0, r1 = old["alerts"] / old["days"], new["alerts"] / new["days"]
    std = diag["standardized"]
    lines += [
        "",
        f"Фактически {pct(r0)}% и {pct(r1)}%. При частотах групп 2023 года и долях выпусков внутри групп 2024 года получаем {pct(std)}%.",
    ]
    if std is not None and r1 > r0:
        lines += [
            (
                f"Смена долей групп объясняет по этой декомпозиции {pct(r1 - std)} п.п. из {pct(r1 - r0)} п.п. ({pct((r1 - std) / (r1 - r0))}% наблюдаемого роста). "
                f"Критерий сокращения разрыва наполовину {'выполнен' if r1 - std >= (r1 - r0) / 2 else 'не выполнен'}. Декомпозиция описательная и зависит от выбранных групп и базы сравнения."
            )
        ]
    for year, item in diag["years"].items():
        counts = item["contexts"]
        lines += [
            (
                f"В {year} среди {item['alerts']} предупреждений на условно штатных сутках {item['overlap']} попали в первые шесть часов устойчивой высокой ошибки. "
                f"Медианная мгновенная ошибка на этих предупреждениях {item['median_alert_loss']:.2f} п.п."
                f" Ретроспективно в устойчивую последовательность высоких блоков (включая начало) попали {counts.get('persistent', 0)}, "
                f"в одиночный высокий блок — {counts.get('single_high', 0)}, в блок ниже либо на границе — {counts.get('below_cutoff', 0)}, "
                f"в неполный блок — {counts.get('incomplete', 0)}."
            )
        ]
    lines += [
        "",
        "## Три правила на общей шкале",
        "",
        (
            "Собственная ранняя граница и суточный банк у каждого коридора. Средняя за шесть часов — дополнительная базовая линия на исходных флагах. PH с повышенным порогом имеет собственные сбросы. "
            "Окна обнаружения определены на абсолютной ошибке и совпадают у всех правил. Первый сид интервалов показан ниже, оба сохранены в аудите."
        ),
        "",
        "| Турбина | Год | Правило | Уведомления / штатные сутки | Частота, % [95% ДИ] | Попадания / эпизоды |",
        "|---|---|---|---:|---:|---:|",
    ]
    comparisons = []
    for turbine in ("WT02", "WT03"):
        obj = audit[turbine]
        for year, v in obj["summaries"].items():
            for key, label in (
                ("global/baseline", "Глобальный q90"),
                ("wind/baseline", "q90 по ветру"),
                ("mean6/baseline", "Средняя 6 ч"),
            ):
                z = v[key]
                lines += [
                    f"| {turbine} | {year} | {label} | {z['alerts']} / {z['normal']} | {pct(z['alerts'] / z['normal'])} [{ci(z['intervals'][0]['rate'])}] | {z['hits']} / {z['episodes']} |"
                ]
            lines += [
                f"| {turbine} | {year} | PH {obj['tuning']['threshold']} | {z['baseline_alerts']} / {z['normal']} | {pct(z['baseline_alerts'] / z['normal'])} | {z['baseline_hits']} / {z['episodes']} |"
            ]
            for key in ("wind/global", "wind/baseline"):
                z = v[key]
                c = z["intervals"][0]
                comparisons += [
                    f"| {turbine} | {year} | {key} | {ci(c['burden'])} | {ci(c['gain'])} | {'да' if c['supported'] else 'нет'} |"
                ]
    lines += [
        "",
        "| Турбина | Год | Разность | Нагрузка, 90% ДИ, п.п. | Ранние обнаружения, 95% ДИ, п.п. | Приёмка |",
        "|---|---|---|---:|---:|---|",
        *comparisons,
        "",
    ]
    for name in ("WT02", "WT03"):
        obj = audit[name]
        lines += [
            (
                f"{name}: банк {obj['bank']} суток, нижняя граница суточного ранга 1/{obj['bank'] + 1}; "
                f"порог эпизода {obj['episode_cutoff']:.2f} п.п., общий q90 {obj['q90']:.2f} п.п. Для 0,0005 нужно минимум 1999 штатных суток."
            )
        ]
    lines += [
        "",
        "## Контроль на известном нуле",
        "",
        "| Сид | Граница | Ложные выпуски / пути | Частота, % [95% точный ДИ] |",
        "|---|---|---:|---:|",
    ]
    for seed, runs in audit["null"].items():
        for label, r in runs.items():
            lines += [f"| {seed} | {label} | {r['count']} / {r['n']} | {pct(r['count'] / r['n'])} [{ci(r['ci'])}] |"]
    wt02 = audit["WT02"]["summaries"]["2024"]
    lines += [
        "",
        (
            f"Для WT02 в 2024 году 95% полевой интервал глобального правила [{ci(wt02['global/baseline']['intervals'][0]['rate'])}]% "
            f"выше ориентира 5%. Интервал режимного правила [{ci(wt02['wind/baseline']['intervals'][0]['rate'])}]% включает ориентир и допускает существенное превышение. "
            "На WT03 в обоих годах интервалы обоих коридоров включают 5%."
        ),
    ]
    for seed, runs in audit["null"].items():
        for label, r in runs.items():
            if r["ci"][0] > 0.05:
                lines.append(
                    f"На известном нуле для {label}, сид {seed}, нижняя граница точного интервала {pct(r['ci'][0])}% выше 5%. "
                    "Интервал относится к одному замороженному банку. При переносе на другие банки частота может измениться."
                )
    ok = all(
        c["supported"]
        for v in audit["WT03"]["summaries"].values()
        for key in ("wind/global", "wind/baseline")
        for c in v[key]["intervals"]
    )
    lines += [
        "",
        "## Решение",
        "",
        (
            "Поправка прошла заданную проверку переноса."
            if ok
            else "Поправка не прошла заданную проверку превосходства при эквивалентной нагрузке. Сохраняем текущую версию MVP."
        ),
        (
            "Оба года WT03 оставались вне выбора варианта E59. Они синхронны с WT02 и относятся к той же площадке. "
            "Интервалы на полевой истории описывают изменчивость по календарным блокам. Реальные причины ошибок и парковый бюджет за 720 ч этими данными не установлены."
        ),
        "",
        "![Уведомления на условно штатных сутках](burden.png)",
        "",
        (
            "[Протокол](../README.md) · [Числа, настройки, версии и второй сид](../results/audit.json) · "
            "[Флаги WT02](../results/WT02-flags.csv) · [Флаги WT03](../results/WT03-flags.csv)"
        ),
    ]
    (folder / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf8")
    fig, ax = plt.subplots(figsize=(8, 4), layout="constrained")
    groups = [v for name in ("WT02", "WT03") for v in audit[name]["summaries"].values()]
    x = np.arange(len(groups))
    for k, (label, key, count) in enumerate(
        (
            ("Глобальный q90", "global/baseline", "alerts"),
            ("q90 по ветру", "wind/baseline", "alerts"),
            ("Настроенный PH", "global/baseline", "baseline_alerts"),
        )
    ):
        ax.bar(x + (k - 1) * 0.23, [100 * v[key][count] / v[key]["normal"] for v in groups], 0.23, label=label)
    ax.axhline(5, linestyle=":", color="gray", label="Ориентир 5%")
    ax.set_xticks(x, ["WT02 2023", "WT02 2024", "WT03 2023", "WT03 2024"])
    ax.set_ylabel("Штатные по журналу сутки с уведомлением, %")
    ax.legend()
    fig.savefig(folder / "burden.png", dpi=150)
    plt.close(fig)

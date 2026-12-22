"""Render only predeclared summaries from exact E243 decisions."""

from decimal import ROUND_CEILING, Context


def display(value):
    return str(Context(prec=5, rounding=ROUND_CEILING).create_decimal(value["upper"]))


def report(s, episodes):
    verdict = {"pass": "выполнен", "fail": "не выполнен", "undefined": "не определён"}[s["verdict"]]
    out = [
        "# E243. Проверка предпосылок и планового решения",
        "",
        (
            f"Практический критерий **{verdict}**. Новых своевременных решений {s['success']}/8 при цели 4/8. "
            f"К сроку доступны {s['available']}/8, требовалось хотя бы 6/8. Все заявки теневые."
        ),
        "",
        "## Две диагностики",
        "",
        "| Проверка | Доступно / задано | Отвержения | Минимум p ↑ | Номер |",
        "|---|---:|---:|---:|---:|",
    ]
    for k, item in s["diagnostics"].items():
        small = item["min"]
        out.append(
            f"| {k} | {item['available']} / {item['slots']} | {item['rejections']} | "
            f"{display(small['p']) if small else '—'} | {small['id'] if small else '—'} |"
        )
    statement = (
        "Общий перенос допущения на все опоры не поддержан."
        if s["reference_rejections"]
        else "Общая совместимость опор остаётся неустановленной."
    )
    alt = (
        "Есть противоречие переносу конкретной альтернативы сертификата на все восемь изменений."
        if s["alternative_rejections"]
        else "Модель сильного роста не подтверждена."
    )
    out.extend(
        [
            "",
            (
                f"{statement} {alt} Отказ на одной опоре не характеризует остальные. Реальная смена внутри опоры сама может объяснить отказ. "
                "Тесты условны на первом бите. Отсутствие отвержения не доказывает модель. Несовпадение с заданной альтернативой допускает другие ухудшения."
            ),
            "",
            (
                "Общий включительный порог диагностик 1/29300. В заранее заданной семье вероятность хотя бы одного ложного отвержения при соблюдении условий ограничена 0,05. "
                "Применение ретроспективное, архивы уже открывались. Бюджет диагностик отделён от контроля числа ложных выпусков за парк."
            ),
            "",
            "## Восемь пар на такте 336",
            "",
            (
                "Слева текущая версия, справа переключённая. Промахи и число флагов по всем источникам посчитаны на тактах 145–336. "
                "При совпадении флагов допуск остаётся один. p округлены вверх только для показа. Решения по точным дробям."
            ),
            "",
            "| Дата | Такты | Промахи | Исходный ранг | После G | Флаги | Заявки | Исход |",
            "|---|---:|---:|---:|---:|---:|---:|---|",
        ]
    )
    labels = {
        "unavailable": "нет окна",
        "no_growth": "нет роста",
        "rank": "ранг",
        "G": "поправка G",
        "no_flag": "нет флага",
        "also_current": "также текущая",
        "success": "успех",
    }
    gaps = []
    for e in episodes:
        cal = e["calendar"]
        if cal["gap"]:
            gaps.append(
                f"{cal['day']} первый разрыв в позиции {cal['gap']['i']} от нуля, {cal['gap']['start']}, "
                f"{', '.join(cal['gap']['errors'])}. Оставлено {cal['through_H']} контрольных тактов. После разрыва подача остановлена."
            )
        fields = []
        for field in ("errors", "raw_p_fixed", "p_fixed", "window_flags", "would_alert"):
            pair = []
            for arm in ("current", "switched"):
                r = e["arms"][arm]
                if not r or not r["at_T"]:
                    pair.append("—")
                    continue
                x = r["at_T"][field]
                if field == "window_flags":
                    x = sum(map(len, x.values()))
                elif field in ("raw_p_fixed", "p_fixed"):
                    x = display(x)
                elif field == "would_alert":
                    x = int(x)
                pair.append(str(x))
            fields.append(" / ".join(pair))
        out.append(f"| {cal['day']} | {cal['through_H']} | {' | '.join(fields)} | {labels[e['stage']]} |")
    losses = s["losses"]
    paired = s["paired"]
    out.extend(
        [
            "",
            *gaps,
            "",
            (
                f"Доля промахов выросла в {s['growth']}/8 парах. В порядке первого препятствия потеряно "
                f"{losses['unavailable']} из-за недоступности, {losses['no_growth']} без роста, {losses['rank']} на исходном ранге, "
                f"{losses['G']} после G, {losses['no_flag']} без флага, {losses['also_current']} при заявке и на текущей версии."
            ),
            "",
            (
                f"Отдельный разбор того же критерия с обеими ветвями дал без G и флага {paired['raw_no_gate']}/8, "
                f"без G с флагом {paired['raw_with_gate']}/8, после G без флага {paired['corrected_no_gate']}/8. "
                "Эти расчёты не дают дополнительных прав выпуска."
            ),
            "",
            (
                f"Поданы {s['runner_facts']} уникальных фактов в 16 раздельных журналах. Проверены {s['retries']} повторов на T. "
                f"Полностью закрыто {s['closed']} журналов. Время доступности — максимум первых допустимых публикаций INDO по префиксу. "
                "Реальное время получения оператором неизвестно."
            ),
            "",
            (
                "Переключение версий смоделировано при воспроизведении. Неизменённый прогноз не удостоверяет нуль. Квота 1/2000 задана на одну ветвь. "
                "Гарантия E[V] ≤ 0,05 за парк из 100 адресов требует выполнения предпосылок на штатных адресах вместе с опорой. "
                "Здесь неизвестен полевой E[V], мощность и сравнительное преимущество. Интервалы для зависимых окон не строились."
            ),
            "",
            "[Сводка](summary.json) · [Решения и сроки](../results/episodes.json) · [Хеши и формат](../results/manifest.json) · [Протокол](../results/protocol.md)",
            "",
            (
                "Contains BMRS data © Elexon Limited copyright and database right 2026. "
                "Правила преобразования и атрибуция приведены в [E240](../../E240-elexon-schedule/README.md) и [E233](../../E233-block-labels/README.md)."
            ),
            "",
        ]
    )
    return "\n".join(out)

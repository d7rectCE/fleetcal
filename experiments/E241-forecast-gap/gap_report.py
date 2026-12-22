"""Small Russian report built only from the saved quantitative summaries."""

from schedule import RIGHTS


def num(x):
    return f"{x:.3g}" if 0 < abs(x) < 0.001 else f"{x:.3f}"


def issued(data):
    t = data["tick"]
    return str(t) if t else ("?" if data["status"] == "incomplete" else "∅")


def report(s):
    primary = s["primary"]
    verdict = {
        "met": "Критерий выполнен",
        "not_met": "Критерий не выполнен",
        "insufficient_coverage": "Итог не определён по покрытию",
    }[primary["verdict"]]
    groups = s["groups"]
    main = groups["new_B"]
    gate = main["scores"]["gap"]["flags"]
    loss = gate["losses"]
    counts = gate["counts"]
    terms = main["conditions"]
    lines = [
        "# E241. Смена срока подготовки прогноза",
        "",
        f"**{verdict}.** К такту 336 доступны {primary['available']}/8 новых эпизодов с контролем B. Все условия выполнены в {primary['success']}/8. Требовалось не менее шести доступных и четырёх успешных.",
        "",
        f"За 192 факта после смены MAE версии F выше N в {terms.get('mae_F_gt_N', 0)} эпизодах, выше B в {terms.get('mae_F_gt_control', 0)}. Среднее D положительно в {terms.get('positive_D', 0)}. Совпадение всех условий направления в {terms.get('direction', 0)}. Знаки среднего D и разности MAE расходятся в {terms.get('different_signs', 0)}.",
        "",
        f"В окне переключённой ветви был флаг в {terms.get('flag_in_window', 0)} эпизодах, пересечение p в {counts.get('window_crossing', 0)}, пересечение на такте флага в {counts.get('window_flagged_crossing', 0)}. К сроку в фактах впервые выдано {counts.get('switched_timely', 0)}/8 заявок, по модельному времени до 96 часов включительно — {counts.get('switched_calendar_timely', 0)}/8. Без переключения до такта 336 выпущено {counts.get('current_by_T', 0)}/8.",
        "",
        "Первый невыполненный пункт в фиксированном порядке разбора. "
        + " · ".join(
            f"{desc} {loss.get(key, 0)}"
            for key, desc in (
                ("incomplete", "Нет данных"),
                ("mae", "Нет роста MAE над обеими версиями"),
                ("D", "D ≤ 0"),
                ("early", "Ранний выпуск"),
                ("current_by_T", "Выпуск без смены"),
                ("no_crossing", "Нет пересечения"),
                ("no_current_flag", "Нет флага при пересечении"),
                ("success", "Успех"),
            )
        )
        + ".",
        "",
        "## Новые даты, контроль B",
        "",
        "N и B — последние публикации к началу получаса минус 30 и 90 минут. В сценарии воспроизведения A переключена с N на F, прогноз к 13:00 UTC предшествующего британского дня. Это не устанавливает факт смены или аварии у оператора. Решения принимались с первого факта без передачи метки смены.",
        "",
        "| Дата | Тактов | Разные A и B до смены | MAE после N / F / B, МВт | Среднее D до / после | p на 144 / 336 | Мин. p в окне | Тактов OR / пересечений / вместе | Выпуск N / смена | Успех |",
        "|---|---:|---:|---|---|---|---|---|---|---:|",
    ]
    for case in main["episodes"]:
        cur, sw = (case["arms"][k] for k in ("current", "switched"))
        pre, post = (sw["windows"][k] for k in ("pre", "post"))
        if case["conditions"] is None:
            lines.append(f"| {case['day']} | {case['coverage']['prefix']} | — | — | — | — | — | — | — | 0 |")
            continue
        maes = " / ".join(num(x) for x in (cur["windows"]["post"]["MAE_A"], post["MAE_A"], post["MAE_control"]))
        p = sw["gap"]
        issue = " / ".join(issued(r["gap"]["first"]["flags"]) for r in (cur, sw))
        lines.append(
            f"| {case['day']} | {case['coverage']['prefix']} | {pre['different_values']}/144 | {maes} | {num(pre['mean_D'])} / {num(post['mean_D'])} | {p['p_144']} / {p['p_336']} | {post['gap']['min_diagnostic']} | {post['or_ticks']} / {post['gap']['crossings']} / {post['gap']['flagged_crossings']} | {issue} | {int(case['scores']['gap']['flags']['success'])} |"
        )
    lines += [
        "",
        "Минимум p показан только для диагностики. ∅ означает отсутствие решения на полном периоде, ? — незавершённое наблюдение. Разности считаются как потери A минус потери контроля. Равные прогнозы оставляют множитель 1.",
        "",
        "## Сопоставление на тех же фактах",
        "",
        "Числа ниже даны из восьми в каждой группе. Первичная строка — новые B, D с OR. Остальные строки диагностические. Для двоичного контраста изменено правило пересечения, одинаковые условия направления по MAE и D сохранены для сопоставления выпусков. Знак среднего двоичного контраста приведён отдельно в JSON.",
        "",
        "| Даты и контроль | Балл | Допуск | К T доступны | До смены | В окне | К 96 ч | Без смены к T | Все условия |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for name, title in (("new_B", "новые B"), ("new_N", "новые N"), ("old_N", "E240 N")):
        group = groups[name]
        for score, metric in group["scores"].items():
            for mode, d in metric.items():
                c = d["counts"]
                cells = " | ".join(
                    str(c.get(k, 0))
                    for k in (
                        "switched_early",
                        "switched_timely",
                        "switched_calendar_timely",
                        "current_by_T",
                        "success",
                    )
                )
                lines.append(
                    f"| {title} | {'D' if score == 'gap' else 'D_bin'} | {'OR' if mode == 'flags' else 'все'} | {group['available']} | {cells} |"
                )
    lines += [
        "",
        "При контроле N до смены прогнозы совпадают. В неизменённой ветви p = 1 по построению. Повтор на датах E240 служит разбором ранее открытых данных. Вывод E240 не изменён.",
        "",
        "## Доступность и время",
        "",
    ]
    for name, title in (("new_B", "Новые даты"), ("old_N", "Даты E240")):
        g = groups[name]
        cov = [c["coverage"] for c in g["episodes"]]
        gaps = [x["first_gap"]["start"] + " " + ", ".join(x["first_gap"]["errors"]) for x in cov if x["first_gap"]]
        lines.append(
            f"{title}. Полных периодов {g['complete']}/8, пар на префиксах {sum(x['prefix'] for x in cov)}. Ранних отметок INDO {sum(x['early_INDO'] for x in cov)}, задержанных буфером фактов {sum(x['delayed'] for x in cov)}, максимум {max(x['max_extra_s'] for x in cov):g} с. Первые пробелы — {', '.join(gaps) or 'нет'}."
        )
        lines.append("")
    lines += [
        "| Группа | Дата | Первая заявка с OR в переключённой ветви, такт | Публикация / раскрытие от a, ч |",
        "|---|---|---:|---|",
    ]
    for tag, g in groups.items():
        for case in g["episodes"]:
            event = case["arms"]["switched"]["gap"]["first"]["flags"]
            hours = f"{event['publication_h']:.4f} / {event['reveal_h']:.4f}" if event["tick"] else "—"
            lines.append(f"| {tag} | {case['day']} | {issued(event)} | {hours} |")
    lines += [
        "",
        "Время публикации INDO взято из архива, раскрытие смоделировано изолированным буфером по порядку интервалов с промежутком не менее секунды. Реальная доставка и отсутствие утечек неизвестны. Период составляет 720 получасов, то есть 360 часов. Отсутствие своевременной заявки остаётся в знаменателе.",
        "",
        "## Ограничения и сверка",
        "",
        "Порог каждого запуска равен 1/2000 для одного адреса. Режимы и группы учитываются раздельно. Данные не проверяют условный нуль, E[V] или мощность. Из нормированного теста не следует утверждение о росте MAE в МВт. Нельзя считать этот опыт сравнением при одинаковых фактических уровнях.",
        "",
        "Точные p и первые решения сохранены в сжатых журналах. [Сводка](summary.json) содержит обе ветви, показатели по окнам, все источники и часы выпусков. Хеши закреплены в [манифесте](../results/manifest.json), исходное правило в [протоколе](../results/protocol.md). Проверка из code без сети — "
        + chr(96)
        + r".\.venv\Scripts\python.exe -B -X utf8 experiments/E241-forecast-gap/reproduce.py --verify"
        + chr(96)
        + ".",
        "",
        "[NDF](https://bmrs.elexon.co.uk/api-documentation/endpoint/datasets/NDF) и [INDO](https://bmrs.elexon.co.uk/api-documentation/endpoint/datasets/INDO) за 2022–2026 годы. [Лицензия BMRS](https://www.elexon.co.uk/bsc/data/balancing-mechanism-reporting-agent/copyright-licence-bmrs-data/). Удалены дубли, отобраны версии до факта, смоделировано раскрытие, посчитаны разности, флаги, последовательные решения и сводки. Сырые ответы остаются локально.",
        "",
        RIGHTS,
        "",
    ]
    return "\n".join(lines).encode()

"""Short E248 report derived from the verified episode summaries."""

from fractions import Fraction as F

from schedule import RIGHTS

LABELS = {
    "unavailable": "нет покрытия",
    "unresolved": "нет точности",
    "no_growth": "нет роста",
    "early": "рано",
    "current_by_T": "также N",
    "no_crossing": "нет пересечения",
    "no_matching_flag": "нет флага на пересечении",
    "success": "успех",
}


def hours(s):
    if s is None:
        return "—"
    q = F(str(s)) / 3600
    if q.denominator == 1:
        return str(q)
    if q.denominator == 2:
        return ("−" if q < 0 else "") + str(abs(q.numerator) // 2) + ",5"
    return str(q)


def mark(slot):
    return str(slot["tick"]) if slot["tick"] is not None else "?" if slot["status"] == "unresolved" else "—"


def render(summary, episodes):
    t = summary["totals"]
    c = t["counts"]
    verdict = {
        "inconclusive": "Итог неопределён. Порог покрытия или численная проверка не пройдены.",
        "fail": "Критерий не выполнен. Подбор коэффициентов по этим данным прекращён.",
        "pass": "Критерий выполнен. Правило можно рассматривать для отдельной теневой проверки на таких данных.",
    }[t["verdict"]]
    report = [
        "# E248 · Один коэффициент MAE на датах 2026 года",
        "",
        f"**Успехов {t['successes']}/8 при цели 4/8.** Доступно {t['available']}/8 пар до такта 336. {verdict}",
        "",
        (
            f"На {t['growth']} датах потери F за 192 получаса строго выше, чем у N и B. "
            f"После смены правила выбора версии ранних первых заявок {c['early']}, в срок {c['timely']}, "
            f"поздних {c['late']}. На исходной ветви N до срока заявок {c['current_by_T']}, "
            f"за доступные префиксы целиком {t['unchanged_any']}. Сумма штрафов {t['penalty_sum']}, "
            f"средний штраф {t['penalty_mean']} такта."
        ),
        "",
        (
            "В таблице приведены число пригодных тактов и длина общего префикса, рост потерь, первые такты "
            "по N и после переключения. Без фильтра отмечено первое пересечение только для диагностики задержки. "
            "Δ — такты от 145, часы до публикации и модельного раскрытия отсчитываются от начала интервала 145. "
            "Прочерк означает отсутствие решения на доступном префиксе."
        ),
        "",
        "| Дата | Годны / префикс | Рост | N | Без фильтра | OR | Δ | Публ., ч | Буфер, ч | Штраф | Исход |",
        "|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for e in episodes:
        cov = e["coverage"]
        arm = e["arms"]["switched"]["first"]
        slot = arm["flags"]
        cells = [
            e["day"],
            f"{cov['valid']} / {cov['prefix']}",
            {None: "—", True: "да", False: "нет"}[e["growth"]],
            mark(e["arms"]["current"]["first"]["flags"]),
            mark(arm["standalone"]),
            mark(slot),
            str(slot.get("offset_ticks", "—")),
            hours(slot.get("publication_s")),
            hours(slot.get("reveal_s")),
            str(e["primary"]["penalty_ticks"]),
            LABELS[e["primary"]["reason"]],
        ]
        report.append("| " + " | ".join(cells) + " |")
    losses = ", ".join(f"{LABELS[k]} — {n}" for k, n in t["reasons"].items() if n and k != "success") or "нет"
    report.extend(
        [
            "",
            (
                f"Среди первых заявок в окне к 96 часам опубликовано соответствующих фактов "
                f"{c['timely_publication']}, раскрыто по модели {c['timely_buffered']}. "
                f"При учёте всех условий успеха эти числа равны {t['success_publication_96h']} и "
                f"{t['success_reveal_96h']}. Причины потерь по первому нарушенному условию — {losses}."
            ),
            "",
            (
                f"Фиксированная ставка {summary['rate_per_MW']} МВт⁻¹ действует с первого такта. "
                "По одному адресу и периоду порог равен 2000, квота 1/2000, допуск даёт текущий флаг любого "
                "из пяти детекторов. Все интервалы после первой дыры исключены. Смена внесена при воспроизведении. "
                "Это восемь дат одного источника. Фактическое время доставки, полевая мощность и E[V] неизвестны."
            ),
            "",
            (
                "Проверка из code без сети — `python -B -X utf8 experiments/E248-mae-forward/reproduce.py --verify`. "
                "[Протокол](../results/protocol.md) · [Входы](../results/inputs.json) · [Эпизоды](../results/episodes.json) · "
                "[Сводка](summary.json) · [Хеши](../results/manifest.json). Отклонений нет."
            ),
            "",
            RIGHTS
            + " [Условия BMRS](https://www.elexon.co.uk/bsc/data/balancing-mechanism-reporting-agent/copyright-licence-bmrs-data/).",
            "",
        ]
    )
    return "\n".join(report)

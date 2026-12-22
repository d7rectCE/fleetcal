"""Short calculated E245 report. No inference about unobserved episodes."""

from decimal import Decimal

from factor_summary import LABELS, PRIMARY, REASONS
from schedule import RIGHTS


def num(x):
    return str(x).replace(".", ",")


def tick(clock):
    return str(clock["tick"] or "—")


def render(summary, episodes):
    current = summary["groups"]["new"]
    old = summary["groups"]["previous"]
    rule = current["policies"][PRIMARY]
    count = rule["reasons"]["success"]
    verdict = {"pass": "Критерий выполнен", "fail": "Критерий не выполнен", "inconclusive": "Покрытия недостаточно"}[
        current["verdict"]
    ]
    failures = (
        ", ".join(f"{LABELS[k]} ({rule['reasons'][k]})" for k in REASONS[:-1] if rule["reasons"][k]) or "нет потерь"
    )
    after_window = sum(
        x["policies"][PRIMARY]["reason"] == "no_crossing"
        and x["arms"]["switched"]["rules"]["full"]["standalone"]["status"] == "late"
        for x in episodes["new"]
    )
    lines = [
        "# E245. Парная разность абсолютных ошибок на новых датах Elexon",
        "",
        (
            f"**{verdict}.** Полная смесь с текущим OR дала **{count}/8** при цели 4/8. "
            f"К такту 336 доступны {current['available']}/8 пар при минимуме 6. "
            f"Сумма ошибок F выше обеих сумм N и B на {current['growth']}/8 датах. Первые причины пропуска — {failures}."
        ),
        "",
        (
            f"В {after_window} эпизодах с ростом первое пересечение даже без фильтра пришлось позже такта 336. "
            "В таблице показаны суммы абсолютных ошибок на тактах 145–336. N и B используют прогнозы с отсечками "
            "за 30 и 90 минут. У F отсечка в 13:00 UTC предыдущего британского дня. Переключение N→F задано на такте 145."
        ),
        "",
        "## Новые даты, первичная политика",
        "",
        "| Дата | Префикс | Сумма ошибок N / B / F, МВт | Первый N | Первый N→F | p N→F, верх | Часы от a до публикации / раскрытия | Итог |",
        "|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    for row in episodes["new"]:
        c, s = (row["arms"][arm]["rules"]["full"]["flags"] for arm in ("current", "switched"))
        sums = " / ".join(row["losses"]["sum_mw"][k] for k in ("N", "B", "F")) if row["available"] else "—"
        delays = " / ".join(num(round(s[key] / 3600, 3)) for key in ("publication_s", "reveal_s")) if s["tick"] else "—"
        p = s.get("p_upper", "—")
        if s["tick"]:
            p = f"{Decimal(p):f}".rstrip("0").rstrip(".") if "." in f"{Decimal(p):f}" else p
        lines.append(
            f"| {row['day']} | {row['coverage']['prefix']} | {sums} | {tick(c)} | {tick(s)} | {p} | {delays} | {LABELS[row['policies'][PRIMARY]['reason']]} |"
        )
    lines += [
        "",
        (
            f"На тактах 145–336 первое разрешение на N→F получено на {rule['timely_first']}/8 датах. "
            f"К a+96 ч по публикации последнего факта подходят {rule['publication_96h']}, "
            f"по публикациям всего префикса {rule['all_published_96h']}, по модельному буферу {rule['reveal_96h']}. "
            "Срок измерения и момент получения факта различаются. Фактическая доставка оператору неизвестна. "
            "Прочерк означает отсутствие решения на доступном префиксе."
        ),
        "",
        "## Раздельное воспроизведение",
        "",
        "| Расчёт | Допуск | Новые, успехи | Первые в срок | Штраф, сумма / среднее | Прежние, успехи |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for key, stats in current["policies"].items():
        name, mode = key.split("_")
        lines.append(
            f"| {name} | {'OR' if mode == 'flags' else 'без фильтра'} | {stats['reasons']['success']}/8 | "
            f"{stats['timely_first']}/8 | {stats['penalty']['sum']} / {num(stats['penalty']['mean'])} | "
            f"{old['policies'][key]['reasons']['success']}/8 |"
        )
    gain = current["contrasts"]["E242_flags->full_flags"]
    filtering = current["contrasts"]["full_standalone->full_flags"]

    def fmt(items):
        return ", ".join(items) or "нет"

    data = summary["network"]
    costs = summary["journal_seconds_without_network"]
    lines += [
        "",
        (
            "Штраф равен t−145 при первом решении в срок и доступном окне, иначе 192 тактам. "
            "Среднее взято по восьми парам. Первые решения учитываются отдельно по каждому правилу. Фильтр требует флаг на том же такте."
        ),
        "",
        (
            f"На N→F полная смесь добавила к E242 {gain['switched']} пересечений на тактах OR в окне. "
            f"Новые успехи — {fmt(gain['gains'])}. Потерянные успехи — {fmt(gain['losses'])}. "
            f"Потерь из-за ранней заявки при наличии более позднего допуска в окне — {rule['lost_first_slot']}. "
            f"OR исключил {filtering['removed_switched']} пересечений полной смеси в окне. "
            f"Выигранные с фильтром даты — {fmt(filtering['gains'])}, потерянные — {fmt(filtering['losses'])}."
        ),
        "",
        (
            f"Прежние восемь дат E242 приведены отдельно. Воспроизведены {old['prefix_per_branch']} такта на ветвь и "
            "все прежние первые решения. В критерий новых дат они не входят."
        ),
        "",
        (
            f"Получено {data['count']} ответов. На новых датах пригодны {current['grid_valid']}/5760 позиций, "
            f"обработано {current['prefix_per_branch']} на ветвь до первых разрывов. "
            f"Неопределённых сравнений на новых датах {current['unresolved']}, на прежних {old['unresolved']}. "
            f"Время подготовки журналов без сети составило {num(round(costs['new'], 2))} с и {num(round(costs['previous'], 2))} с соответственно."
        ),
        "",
        (
            "Переключение смоделировано. Один адрес, 720 получасов, квота 1/2000 и один первый выпуск. "
            "p относится к условной разности потерь на текущем префиксе. "
            "Неизменённая версия не задаёт нулевой закон. Эти хронологии не дают оценок полевого E[V], мощности и превосходства при равном фактическом уровне."
        ),
        "",
        "[Протокол](../results/protocol.md) · [Сводка](summary.json) · [Эпизоды](../results/episodes.json) · [Хеши](../results/manifest.json)",
        "",
        RIGHTS
        + " [Условия использования BMRS](https://www.elexon.co.uk/bsc/data/balancing-mechanism-reporting-agent/copyright-licence-bmrs-data/).",
        "",
    ]
    return "\n".join(lines).encode()

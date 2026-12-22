"""E240 denominators and predeclared paired outcomes. No model selection."""

from collections import Counter
from decimal import ROUND_CEILING, Context, Decimal

from policies import ARMS, RULES
from schedule import CALENDAR, RIGHTS, H, check

MODES = ("planned", "continuous")
CONDITIONS = ("switched", "no_current", "more_misses", "success")


def classify(available, success):
    check(0 <= success <= available <= 8, "denominators")
    return "insufficient_coverage" if available < 6 else "met" if success >= 4 else "not_met"


def summary_of(case):
    """Keep arbitrary-length diagnostics and each publication in the compressed journal."""
    out = {k: v for k, v in case.items() if k != "arms"}
    out["arms"] = {}
    for arm, a in case["arms"].items():
        out["arms"][arm] = {k: v for k, v in a.items() if k not in ("p_now", "flags")}
        out["arms"][arm]["p_now_T"] = a["p_now"][335] if case["available"] else None
    return out


def score(cases, mode, rule):
    usable = [c for c in cases if c["available"]]
    tests = [c["tests"][mode][rule] for c in usable]
    conditions = {k: sum(t[k] for t in tests) for k in CONDITIONS}
    pairs = Counter(
        ("both" if r["current"] else "switched_only")
        if r["switched"]
        else ("current_only" if r["current"] else "neither")
        for r in tests
    )
    data = {
        "conditions": conditions,
        "timely_pairs": {k: pairs[k] for k in ("both", "current_only", "switched_only", "neither")},
        "not_assessable_T": len(cases) - len(usable),
    }
    for arm in ARMS:
        bins = Counter()
        complete = 0
        all_issues = 0
        full_issues = 0
        for c in cases:
            policy = c["arms"][arm][mode]
            first = policy["decisions"][rule] if policy else None
            bins[first["status"] if first else "incomplete"] += 1
            issued = bool(first and first["tick"])
            all_issues += issued
            if c["coverage"]["through_H"] == H:
                complete += 1
                full_issues += issued
        data[arm] = {
            "first": {k: bins[k] for k in ("early", "timely", "late", "none", "incomplete")},
            "observed_issues": all_issues,
            "complete_H": complete,
            "issues_complete_H": full_issues,
        }
    return data


def aggregate(cases):
    check([c["coverage"]["day"] for c in cases] == list(map(str, CALENDAR)), "episode order")
    coverage = [c["coverage"] for c in cases]
    gates = {mode: {s: score(cases, mode, s) for s in RULES} for mode in MODES}
    primary = gates["planned"]["or"]["conditions"]
    available = sum(c["available"] for c in cases)
    reasons = Counter()
    for cov in coverage:
        reasons.update(cov["errors"])
    flags = {}
    for name in ARMS:
        counts = [c["arms"][name].get("raw_ticks", {}) for c in cases]
        flags[name] = {
            s: {
                "prefix_ticks": sum(len(r.get(s, [])) for r in counts),
                "window_ticks_delivered": sum(145 <= t <= 336 for r in counts for t in r.get(s, [])),
                "gate_T": sum(
                    c["available"] and bool(set(range(145, 337)).intersection(r.get(s, [])))
                    for r, c in zip(counts, cases, strict=True)
                ),
            }
            for s in RULES[1:]
        }
    return {
        "rights": RIGHTS,
        "conditions": primary,
        "available_T": available,
        "complete_H": sum(c["through_H"] == 720 for c in coverage),
        "verdict": classify(available, primary["success"]),
        "denominator": 8,
        "coverage": {
            "grid": 1440 * 8,
            "valid_pairs": sum(c["valid_total"] for c in coverage),
            "prefix_slots": sum(c["prefix"] for c in coverage),
            "reasons": dict(reasons),
            "early_INDO_intervals": sum(c["early_INDO_intervals"] for c in coverage),
            "early_INDO_instants": sum(c["early_INDO_instants"] for c in coverage),
            "blocked_by_previous": sum(c["blocked_by_previous"] for c in coverage),
        },
        "D_star": {a: sum(c["arms"][a].get("D_star") is True for c in cases) for a in ARMS},
        "raw": flags,
        "policies": gates,
        "episodes": cases,
    }


def indicator(v):
    return "—" if v is None else str(int(v))


def rounded(s):
    if not s:
        return "—"
    a, _, b = s.partition("/")
    return str(Context(prec=5, rounding=ROUND_CEILING).divide(Decimal(a), Decimal(b or 1)))


def pair(c, which):
    values = []
    for arm in ARMS:
        a = c["arms"][arm]
        values.append(which(a) if a["planned"] else "—")
    return " / ".join(values)


def label(a, mode, rule):
    row = a[mode]["decisions"][rule]
    if row["tick"] is None:
        return "?" if row["status"] == "incomplete" else "∅"
    return str(row["tick"])


def error_metrics(period, arm):
    r = period[arm]
    if not period["valid"]:
        return "—"
    return f"{r['MAE_MW']:.1f} · {r['MAPE'] * 100:.3f}% · {r['errors']}/{period['valid']} ({r['rate'] * 100:.2f}%)"


def report(s):
    c = s["conditions"]
    head = s["coverage"]
    verdict = {
        "met": "Критерий выполнен",
        "not_met": "Критерий не выполнен",
        "insufficient_coverage": "Итог не определён из-за покрытия",
    }[s["verdict"]]
    lines = [
        "# E240. Переход на дальний прогноз в архиве Elexon",
        "",
        f"**{verdict}.** К сроку доступны {s['available_T']}/8, все три условия выполнены в {c['success']}/8. Требовалось не менее шести доступных эпизодов и четырёх успехов на исходных восьми.",
        "",
        f"В доступных эпизодах план с OR дал решение после смены в {c['switched']}, без смены решение отсутствовало в {c['no_current']}, доля промахов выросла в {c['more_misses']}. Одна система, в каждой ветви одно право выпуска на политику. Ветви и политики оцениваются раздельно.",
        "",
        "В каждой паре слева текущий прогноз, справа переключение. Смена — операция воспроизведения. Она не устанавливает переход или сбой Elexon либо NESO. Сигнал двусторонний, направление ошибок проверено отдельно.",
        "",
        "| Дата в Великобритании | Пар / 1440 | Префикс | Тактов к T / H | Первый разрыв UTC | Готовность T по архиву UTC | После смены есть | Без смены нет | Рост промахов | Успех |",
        "|---|---:|---:|---|---|---|---:|---:|---:|---:|",
    ]
    for row in s["episodes"]:
        o = row["coverage"]
        gap = o["gap"]
        reason = gap["start"] + " " + ", ".join(gap["errors"]) if gap else "—"
        terms = " | ".join(indicator(row["primary"][k]) for k in CONDITIONS)
        lines.append(
            f"| {o['day']} | {o['valid_total']} | {o['prefix']} | {o['through_T']} / {o['through_H']} | {reason} | {o['available_T'] or '—'} | {terms} |"
        )
    lines.extend(
        [
            "",
            f"Валидны {head['valid_pairs']}/{head['grid']} пар. До первой дыры передано {head['prefix_slots']} получасов с опорой. Полное покрытие H в {s['complete_H']}/8. Причины пропусков по полям — {head['reasons'] or 'пропусков нет'}. При неполном T три условия не оценены, успех не засчитан.",
            f"Отдельно исключены {head['early_INDO_instants']} отметок INDO раньше конца интервала на {head['early_INDO_intervals']} интервалах. Ранее опубликованных фактов, задержанных предыдущими в префиксе, — {head['blocked_by_previous']}.",
            "",
            "Ключом служит начало получаса. Для текущей версии выбрана последняя публикация NDF границы N до начала минус 30 минут включительно, для дальней — до 13:00 UTC предыдущего британского дня включительно. Для INDO взята первая публикация не раньше конца того же получаса. Время в архиве не даёт задержки у конкретного потребителя. Выгрузка записана отдельно.",
            "",
            "## Сопоставимые прогнозы",
            "",
            "В ячейках указаны MAE в МВт, MAPE и промахи строго свыше 2%. Знаменатель — все валидные пары в фиксированном отрезке, включая записи после разрыва только в описании качества. До смены версии в двух журналах совпадают.",
            "",
            "| Дата | До смены, обе ветви (864) | Текущая (192) | Смена (192) | Разные публикации / значения / биты за 192 | Задержка INDO от конца, медиана / максимум, с |",
            "|---|---|---|---|---|---|",
        ]
    )
    for row in s["episodes"]:
        q = row["quality"]
        p = q["post"]
        o = row["coverage"]
        d = o["actual_delay_s"]
        delay = f"{d['median']:g} / {d['max']:g}" if d else "—"
        lines.append(
            f"| {o['day']} | {error_metrics(q['early'], 'current')} | {error_metrics(p, 'current')} | {error_metrics(p, 'switched')} | {p['different_publications']} / {p['different_values']} / {p['different_bits']} | {delay} |"
        )
    lines.extend(
        [
            "",
            "## Первые решения",
            "",
            "Опора 720, контроль 720, c = 145, T = 336. Фильтр OR в плане требует хотя бы один флаг на [145, 336], в потоке — флаг на самом такте решения. Для каждой политики показан первый выпуск, ∅ означает отсутствие решения, ? — незавершённый горизонт. При неполном окне учтены только полученные флаги. Значения p в таблице округлены вверх до пяти значащих цифр. Все сравнения с 1/2000 точные.",
            "",
            "| Дата | p_fixed | p_now на T | Флагов OR на [145,336] | План OR | План без фильтра | Поток OR | Поток без фильтра |",
            "|---|---|---|---|---|---|---|---|",
        ]
    )
    for row in s["episodes"]:
        p = pair(row, lambda a: rounded(a["planned"]["p_fixed"]))
        now = pair(row, lambda a: rounded(a["p_now_T"]))
        flags = pair(row, lambda a: str(sum(145 <= t <= 336 for t in a["raw_ticks"]["or"])))
        decisions = [pair(row, lambda a, m=m, r=r: label(a, m, r)) for m in MODES for r in ("or", "standalone")]
        lines.append(f"| {row['coverage']['day']} | {p} | {now} | {flags} | " + " | ".join(decisions) + " |")
    lines.extend(
        [
            "",
            f"Чистая ступенька D* к сроку встретилась {s['D_star']['current']} / {s['D_star']['switched']} раз. Своевременность потока оценивается по первому выпуску на [145,336]. Расход до начала окна не возвращается. Время выдачи — максимум публикаций на префиксе. Такты не равны часам получения данных.",
            "",
            "| Политика | Оба / текущая / смена / ни одна к сроку | Рано / вовремя / поздно / нет / неполно, текущая | То же, смена | Выпуски на полных H |",
            "|---|---|---|---|---|",
        ]
    )
    for mode in MODES:
        for rule in ("or", "standalone"):
            data = s["policies"][mode][rule]
            cells = [
                " / ".join(map(str, x.values()))
                for x in (data["timely_pairs"], data["current"]["first"], data["switched"]["first"])
            ]
            count = " / ".join(str(data[a]["issues_complete_H"]) for a in ARMS)
            lines.append(f"| {mode} {rule} | " + " | ".join(cells) + f" | {count} |")
    lines.extend(
        [
            "",
            "| Источник | Тактов с флагом на префиксе | В том числе на [145,336] | Эпизодов с флагом в окне и доступным T |",
            "|---|---|---|---|",
        ]
    )
    for source in RULES[1:]:
        totals = [
            " / ".join(str(s["raw"][arm][source][key]) for arm in ARMS)
            for key in ("prefix_ticks", "window_ticks_delivered", "gate_T")
        ]
        lines.append(f"| {source} | " + " | ".join(totals) + " |")
    z = s["inputs"]
    lines.extend(
        [
            "",
            "## Границы и воспроизведение",
            "",
            "Ни однородность бинарной марковской цепи, ни фактический уровень на этом источнике не установлены. Исходы не оценивают мощность или частоту ложных тревог. Квота действует для одного адреса и испытания при модельном нуле. Итог по восьми эпизодам описывает этот сценарий.",
            "",
            f"Получено {z['responses']} суточных ответов. SHA-256 исходного [протокола](../results/protocol.md) `{z['protocol']}`, индекса кэша `{z['cache_index']}`. Хеши отдельных ответов и время выгрузки находятся в восьми входных манифестах в results. Файлы *.json.gz содержат сетку, публикации, исключения, два потока, точные p и все флаги, включая повторы. [Сводка](summary.json) содержит первые решения, отдельные детекторы и покрытие. [Манифест](../results/manifest.json) связывает входы и выходы.",
            "",
            r"Из code для сверки без сети выполнить `.\.venv\Scripts\python.exe -B -X utf8 experiments/E240-elexon-schedule/reproduce.py --verify`.",
            "",
            "[NDF](https://bmrs.elexon.co.uk/api-documentation/endpoint/datasets/NDF) и [INDO](https://bmrs.elexon.co.uk/api-documentation/endpoint/datasets/INDO) за 2022–2026 годы. [Лицензия BMRS](https://www.elexon.co.uk/bsc/data/balancing-mechanism-reporting-agent/copyright-licence-bmrs-data/). Локальное устранение дублей, отбор версий по времени, объединение получасов, бинаризация, последовательный пересчёт и агрегация. Исходные ответы не публикуются.",
            "",
            RIGHTS,
            "",
        ]
    )
    return "\n".join(lines).encode()

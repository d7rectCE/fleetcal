"""Readable summaries of proofs, separating publication and simulated disclosure."""

from fractions import Fraction as F

from certificate import FIRST, LAST, SCALES, THRESHOLD, UNIT
from record import RIGHTS, require


def summarize(study, proofs, validation):
    results = {}
    for s in SCALES:
        details = validation["checks"][s]
        verdict = details["verdict"]
        if verdict != "yes":
            results[s] = details
            continue
        hits = []
        previous = []
        table = {}
        for d, entry in details["first_decisions"].items():
            line = {"success": entry["success"]}
            for arm in ("current", "switched"):
                e = entry[arm]
                tests = e["checks"]
                first = e["first"]
                before = tests if first is None else tests[:-1]
                upper = max((h for _, _, h in before), default=0)
                require(upper < THRESHOLD, "earlier crossing")
                previous.extend(h for _, _, h in before)
                lower = None
                if first is not None:
                    lower = tests[-1][1]
                    require(tests[-1][0] == first and lower >= THRESHOLD, "uncertain hit")
                    hits.append(lower)
                line[arm] = {
                    "first": e["clock"],
                    "flags": e["flags"],
                    "before": len(before),
                    "max_before_upper": upper,
                    "first_lower": lower,
                }
            table[d] = line
        results[s] = {
            "verdict": verdict,
            "nodes": len(proofs[s]["atoms"]),
            "rows": table,
            "successes": sum(x["success"] for x in table.values()),
            "upper_count": len(previous),
            "lower_count": len(hits),
            "max_before_upper": max(previous, default=0),
            "min_first_lower": min(hits),
        }
    return {
        "rights": RIGHTS,
        "questions": results,
        "episodes": study.structure(),
        "K": 100,
        "alpha": "1/20",
        "q": "1/2000",
        "H": 720,
        "window": [FIRST, LAST],
        "current_OR": True,
        "threshold": 2000,
        "evidence_unit": UNIT,
        "primary": "first_gap",
        "registered_E245": 2,
        "deviations": [],
    }


def hour(raw):
    q = F(raw)
    if (q * 2).denominator != 1 or q < 0:
        return str(q)
    return str(q.numerator) if q.denominator == 1 else f"{int(2 * q) // 2},5"


def cell(entry):
    mark = entry["first"]
    if mark is None:
        return "—"
    return f"{mark['tick']} / {hour(mark['publication_hours'])} / {hour(mark['buffered_hours'])}"


def render(summary):
    r = summary["questions"]
    headings = {"first_gap": "Масштаб первого расхождения", "one_MW": "Единица 1 МВт"}
    lines = ["# E247 · Существует ли одна смесь для четырёх дат", ""]
    for s, item in r.items():
        name = headings[s]
        if item["verdict"] == "yes":
            n = item["nodes"]
            lines.append(
                f"**{name}.** Одна мера с числом атомов {n} даёт {item['successes']}/8. "
                f"Число допусков со строгим верхом ниже порога до выпуска или срока равно {item['upper_count']}. "
                f"Подтверждено первых пересечений с флагом — {item['lower_count']}."
            )
        elif item["verdict"] == "no":
            lines.append(f"**{name}.** Совместимость исключена строгим верхом на всей полуоси.")
        else:
            lines.append(f"**{name}.** Вопрос остался открытым.")
        lines.append("")
    if all(item["verdict"] == "yes" for item in r.values()):
        lines.extend(
            [
                (
                    "Первая пара столбцов решений относится к основной постановке в единицах первого расхождения, "
                    "последняя к отдельной диагностике. В ячейках приведены такт, часы до публикации и до модельного "
                    "раскрытия от начала такта 145. Прочерк означает отсутствие выпуска до 336 включительно."
                ),
                "",
                "| Дата | Рост | N, основная | Смена, основная | N, 1 МВт | Смена, 1 МВт |",
                "|---|---|---:|---:|---:|---:|",
            ]
        )
        for d, episode in summary["episodes"].items():
            cells = [d, "да" if episode["growth"] else "нет"]
            cells.extend(cell(r[u]["rows"][d][a]) for u in SCALES for a in ("current", "switched"))
            lines.append("| " + " | ".join(cells) + " |")
        lines.append("")
    lines.extend(
        [
            (
                "В обеих постановках сохранены текущий OR пяти детекторов, один слот и порог 2000. Для проверки брали "
                "весь префикс с первого такта. В основной постановке общий узел λ означает λ/u в МВт⁻¹ на конкретной "
                "ветви. Порог включителен. Все более ранние допуски должны быть строго ниже него."
            ),
            "",
            (
                "В файле проверки у каждого допущенного такта до первой заявки включительно записаны две целые "
                "границы интеграла в единицах 10⁻¹⁸. Полином посчитан точно. Для положительного x и M=2⁹⁶ "
                "оценки (1+x/M)ᴹ и (1−x/M)⁻ᴹ ограничивают exp(x) с двух сторон. При каждом возведении в квадрат "
                "границы округляются наружу. За индивидуальной границей хвоста достаточно интервала [0, 1]."
            ),
            "",
            (
                "Даты и ответы уже были известны. Поиск остановлен на первом доказанном ответе для каждой постановки. "
                "Свидетельства нельзя выдавать за заранее выбранные правила. У зарегистрированной смеси E245 остаётся 2/8. "
                "Нет оценки будущей мощности, полевого E[V] или фактической доставки."
            ),
            "",
            (
                "Проверка из code без поиска — `python -B -X utf8 experiments/E247-common-mixture/validate.py`. "
                "[Свидетельства](../results/certificates.json) · [Проверка](../results/validation.json) · "
                "[Сводка](summary.json) · [Хеши](../results/manifest.json) · [Протокол](../results/protocol.md). "
                "Отклонений нет."
            ),
            "",
            RIGHTS
            + " [Условия BMRS](https://www.elexon.co.uk/bsc/data/balancing-mechanism-reporting-agent/copyright-licence-bmrs-data/).",
            "",
        ]
    )
    return "\n".join(lines)

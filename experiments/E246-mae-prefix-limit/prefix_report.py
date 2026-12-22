"""Compact table rendered only from certified results."""

from fractions import Fraction as F


def label(first):
    return str(first["tick"]) if first else "—"


def interval(stat):
    return f"{stat['count']} / {label(stat['first'])}"


def hours(first):
    if not first:
        return "—"
    q = F(first["reveal_hours"])
    if (q * 10).denominator == 1:
        return f"{int(q * 10) // 10},{int(q * 10) % 10}"
    return str(q)


def render(summary):
    counts = summary["totals"]
    gated, plain = (counts["modes"][name] for name in ("flags", "standalone"))
    u, l = gated["U"]["upper"], gated["L"]["upper"]
    reg = gated["registered"]
    decision = (
        "На этих датах смена плотности или дискретная смесь не могут дать 4/8. "
        "Поиск смеси для этого множителя и окна прекращаем."
        if u < 4
        else "Верх не исключает 4/8. Существование единого заранее выбранного правила остаётся открытым."
    )
    scope = (
        "Уже слабый нуль исключает 4/8 в указанном локальном классе."
        if l < 4
        else "Одна граница по слабому нулю не исключает 4/8 у других локальных процедур."
    )
    lines = [
        "# E246 · Срок подтверждения роста MAE",
        "",
        (
            f"**С текущим OR пяти детекторов верх для всех смесей E245 равен {u}/8 при цели 4/8.** {decision} "
            f"Для локальной детерминированной процедуры верх по L равен {l}/8. {scope}"
        ),
        "",
        (
            f"Без фильтра верх по U равен {plain['U']['upper']}/8, по L равен {plain['L']['upper']}/8. "
            f"Зарегистрированная полная смесь с OR дала {reg['success']}/8, из них {reg['success_revealed_by_96h']} "
            f"с модельным раскрытием к 96 ч. Без фильтра получилось {plain['registered']['success']}/8."
        ),
        "",
        (
            "В каждой ячейке L и U показаны число не исключённых тактов и первый из них. "
            "OR означает число тактов с текущим флагом. Последние столбцы относятся к первому выпуску E245 с OR "
            "на переключённой ветви за все 720 тактов и к часам от начала такта 145 до модельного раскрытия. "
            "Доступно по 192 такта на дату. Успех требует строгого роста потерь F против N и B."
        ),
        "",
        "| Дата | Рост | OR | L с OR | U с OR | L без | U без | E245 | Часы |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for ep in summary["episodes"]:
        a, b = ep["modes"]["flags"], ep["modes"]["standalone"]
        first = a["registered"]["switched"]
        cells = [
            ep["day"],
            "да" if ep["growth"] else "нет",
            str(a["eligible"]),
            interval(a["L"]),
            interval(a["U"]),
            interval(b["L"]),
            interval(b["U"]),
            label(first),
            hours(first),
        ]
        lines.append("| " + " | ".join(cells) + " |")
    lines.extend(
        [
            "",
            (
                f"С OR осталось {gated['U']['witnesses']} тактов со свидетельством и {gated['U']['unresolved']} "
                f"неразрешённых. Среди всех {counts['prefixes']} префиксов таких тактов соответственно "
                f"{plain['U']['witnesses']} и {plain['U']['unresolved']}. Неопределённость включена в верх. "
                f"Все {plain['registered']['crossings']} текущих пересечений полной смеси в окне сохранены, "
                f"из них {reg['crossings']} совпали с флагом."
            ),
            "",
            (
                "Для верхов сняты ограничения первого слота и отсутствия заявки на N. У фактической политики оба "
                "ограничения сохранены. L относится к свободному условному закону ответа и индивидуальной гарантии "
                "q=1/2000 на истинном префиксе. U охватывает общий λ внутри каждого произведения. "
                "Эти границы не дают рабочего p, полевого E[V], мощности или времени доставки. Даты уже изучались в E245."
            ),
            "",
            (
                "Проверка из code — `python -B -X utf8 experiments/E246-mae-prefix-limit/reproduce.py --verify`. "
                "[Протокол](../results/protocol.md) · [Математика](../../../docs/research/mae-prefix-limit.md) · "
                "[Префиксы](../results/prefixes.jsonl) · [Сводка](summary.json) · [Хеши](../results/manifest.json). "
                "Отклонений от протокола нет."
            ),
            "",
            summary["rights"]
            + " [Условия BMRS](https://www.elexon.co.uk/bsc/data/balancing-mechanism-reporting-agent/copyright-licence-bmrs-data/).",
            "",
        ]
    )
    return "\n".join(lines)

"""Produce a descriptive table of bounds and first decisions on the frozen paths."""

from decimal import Decimal
from fractions import Fraction as F


def timing(result):
    t = result["tick"]
    if t is None:
        return "?" if result["status"] == "incomplete" else "∅"
    return str(t)


def pair(c, which):
    return " / ".join(str(which(c["arms"][arm])) for arm in ("current", "switched"))


def num(ratio):
    return "—" if ratio is None else f"{float(F(ratio)):.4f}"


def p_text(p):
    return "—" if p is None else str(Decimal(p).normalize())


def render(s):
    totals = s["totals"]
    f, a = (totals[m] for m in ("flags", "standalone"))
    headline = {
        "insufficient_coverage": "Недостаточно данных к сроку",
        "excluded_for_family": "Цель исключена для рассматриваемой семьи с фильтром",
        "fixed_not_met": "Фиксированное правило не достигло цели",
        "fixed_met": "Фиксированное правило достигло цели на известных траекториях",
    }[totals["verdict"]]
    lines = [
        "# E242. Разность MAE в исходных единицах",
        "",
        f"**{headline}.** Доступны {totals['available']}/8. Требовалось не менее шести доступных эпизодов и четырёх успехов из восьми. В {totals['growth']}/8 MAE дальнего прогноза F за 192 факта выше MAE текущего N и контроля B.",
        "",
        f"Для выпуска на текущем флаге верхняя граница равна {f.get('upper', 0)}/8, фактический счёт фиксированного правила {f.get('success', 0)}/8. Разрыв составляет {f['ceiling_gap']}. Без фильтра граница {a.get('upper', 0)}/8 и счёт {a.get('success', 0)}/8.",
        "",
        "Верх получен максимизацией по неотрицательной ставке отдельно на каждом префиксе. Он игнорирует ранний расход и выпуски в исходной ветви. Возможность пересечения по максимуму не даёт разрешения на выпуск и не доказывает достижимость всего счёта одной смесью.",
        "",
        "## Необходимое условие",
        "",
        "В парах сначала указана исходная ветвь с N, затем переключённая с F с такта 145. Максимумы показателя x = log U и число тактов с U ≥ 2000 относятся к переключённой ветви на тактах 145–336. Здесь и далее OR требует флаг на самом такте.",
        "",
        "| Дата | Префикс | u, МВт | Ненулевых пар к T | MAE окна N / F / B, МВт | max x все / OR | Тактов U ≥ 2000 все / OR |",
        "|---|---:|---|---|---|---|---|",
    ]
    for c in s["episodes"]:
        w = c["arms"]["switched"]["modes"]
        maes = " / ".join(num(c["MAE"][k]) for k in ("N", "F", "B")) if c["available"] else "—"
        peak = " / ".join(num(w[m]["largest_exponent"]) for m in ("standalone", "flags"))
        n = " / ".join(str(w[m]["possible_ticks"]) for m in ("standalone", "flags"))
        lines.append(
            f"| {c['day']} | {c['prefix']} | {pair(c, lambda x: x['u'] or '—')} | {pair(c, lambda x: x['nonzero_to_T'])} | {maes} | {peak} | {n} |"
        )
    lines += [
        "",
        "## Фиксированное правило",
        "",
        "Одно начало, u зафиксировано при первом расхождении, ρ = 45 и полином степени 48. Для переключённой ветви показаны суммы Z к такту 336 и за 192 факта, p на двух тактах и минимум p в окне. Минимум дан только для разбора. Решения по точным дробям, p показаны с округлением вверх на сетке 10⁻²⁴.",
        "",
        "| Дата | ΣZ префикс / окно | p на 144 | p на 336 | min p в окне | Пересечений все / OR | Первый выпуск OR | Первый без фильтра | Успех OR |",
        "|---|---|---|---|---|---|---|---|---:|",
    ]
    for c in s["episodes"]:
        sw = c["arms"]["switched"]
        n = " / ".join(str(sw["modes"][m]["crossings"]) for m in ("standalone", "flags"))
        first = pair(c, lambda x: timing(x["modes"]["flags"]["first"]))
        alone = pair(c, lambda x: timing(x["modes"]["standalone"]["first"]))
        yes = int(c["available"] and c["modes"]["flags"]["success"])
        lines.append(
            f"| {c['day']} | {sw['sum_Z_prefix_T'] or '—'} / {sw['sum_Z_window']} | {p_text(sw['p_144'])} | {p_text(sw['p_336'])} | {p_text(sw['window_min_p_diagnostic'])} | {n} | {first} | {alone} | {yes} |"
        )
    lines += [
        "",
        "∅ означает отсутствие решения на полном периоде, ? — отсутствие на неполном префиксе. Успех требует первого выпуска на 145–336, отсутствия выпуска в исходной ветви до 336 включительно и роста MAE над N и B в окне. Нуль процедуры относится ко всему префиксу с первого факта.",
        "",
        f"В окне переключённой ветви пересечение было в {a.get('window_crossing', 0)}/8, на текущем флаге в {f.get('window_crossing', 0)}/8. При фильтрации потеряно по верхней границе {totals['loss_flag_upper']} эпизодов, по наличию пересечения {totals['loss_flag_crossing']}, по парному успеху {totals['loss_flag_success']}. Ранних первых выпусков с OR в переключённой ветви {f.get('switched_early', 0)}, из них с повторным пересечением в окне {f.get('lost_to_early', 0)}. Исходных выпусков к T с OR {f.get('current_by_T', 0)}.",
        "",
        f"У прежнего нормированного правила E241 при пересчёте по условиям E242 с OR {f.get('E241_success', 0)}/8 и без флага {a.get('E241_success', 0)}/8. Знак среднего D не участвует в этой описательной метрике. Исходный вердикт E241 не изменён.",
        "",
        "## Срок от даты переключения",
        "",
        "Для первого выпуска в переключённой ветви указаны число получасов до конца интервала и часы до публикации INDO и модельного раскрытия. Все восемь дат остаются в таблице, включая пропуски и поздние решения.",
        "",
        "| Дата | OR, получасов · публикация / раскрытие, ч | Без фильтра, те же единицы | Первые выпуски E241 с OR |",
        "|---|---|---|---|",
    ]
    for c in s["episodes"]:
        values = []
        for m in ("flags", "standalone"):
            r = c["arms"]["switched"]["modes"][m]["first"]
            values.append(
                timing(r)
                if r["tick"] is None
                else f"{r['intervals_to_end']} · {r['publication_h']:.4f} / {r['reveal_h']:.4f}"
            )
        lines.append(
            f"| {c['day']} | {' | '.join(values)} | {pair(c, lambda x: timing(x['modes']['flags']['E241_first']))} |"
        )
    lines += [
        "",
        "## Область вывода",
        "",
        "Восемь траекторий new_B уже использованы в E241. Переключение введено в сценарий воспроизведения. Архив не доказывает реальность доставки через изолированный буфер, соблюдение нуля или причину изменения потерь. Здесь нет эмпирической оценки E[V], мощности или превосходства. Один период охватывает 720 получасов. Квота 1/2000 задана на один адрес и одну политику.",
        "",
        "Граница относится лишь к вероятностным смесям экспонент с постоянной ставкой λ ≥ 0 внутри каждой компоненты, прежним началом и тем же предсказуемым диапазоном. Она не исключает другие начала, предположения и семейства тестов. Подбора по результату не проводилось.",
        "",
        "См. [протокол](../results/protocol.md), [проверки](../results/pilot.json), [входы](../results/inputs.json), [сводку](summary.json) и [манифест](../results/manifest.json). Сверка из code без сети — "
        + chr(96)
        + r".\.venv\Scripts\python.exe -B -X utf8 experiments/E242-mae-limit/reproduce.py --verify"
        + chr(96)
        + ".",
        "",
        "[NDF](https://bmrs.elexon.co.uk/api-documentation/endpoint/datasets/NDF) и [INDO](https://bmrs.elexon.co.uk/api-documentation/endpoint/datasets/INDO), 2022–2025. [Лицензия BMRS](https://www.elexon.co.uk/bsc/data/balancing-mechanism-reporting-agent/copyright-licence-bmrs-data/). Использованы преобразованные временные ряды E241, рассчитаны разности, их префиксные суммы, границы и первые решения.",
        "",
        s["rights"],
        "",
    ]
    return "\n".join(lines).encode()

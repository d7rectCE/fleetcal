"""Verify E212 records and generate the report, metrics and figure."""

import hashlib
import json
from fractions import Fraction
from math import ceil

import matplotlib
import numpy as np
from run import COHORTS, FULL_COUNTS, HERE, HORIZON, METHODS, ONSET, source_hashes
from scipy.stats import beta

from fleetcal.native import NativeBank

matplotlib.use("Agg")
import matplotlib.pyplot as plt

SEEDS = (21201, 21202)
QUOTAS = {10: Fraction(1, 200), 100: Fraction(1, 2000)}
LABELS = {"adwin": "ADWIN", "ddm": "DDM", "ph": "Page–Hinkley", "mean32": "Средняя-32"}
ALTERNATIVES = {"step25": "Скачок до 25%", "step45": "Скачок до 45%", "ramp45": "Тренд до 45%"}
MISS = HORIZON - ONSET + 1
ALERT_PRICE = 24
ABSENT = HORIZON + 1
COLORS = ("#006d77", "#b44b30", "#6256a5", "#465560")


def load_cell(output, status, seed, cohort, method):
    name = f"{seed}-{cohort}-{method}.npz"
    file = output / name
    entry = status["cells"][name]
    if hashlib.sha256(file.read_bytes()).hexdigest() != entry["sha256"]:
        raise ValueError(f"incorrect file hash: {name}")
    with np.load(file) as saved:
        data = dict(saved)
    expected = FULL_COUNTS[COHORTS.index(cohort)]
    offsets = data["offsets"]
    maxima = data["maxima"]
    ticks = data["ticks"]
    scores = data["scores"]
    counts = data["counts"]
    nonempty = counts > 0
    lengths = np.diff(offsets)
    if len(maxima) != expected or entry["paths"] != expected or len(offsets) != expected + 1:
        raise ValueError(f"incorrect path count: {name}")
    if not (offsets[0] == 0 and offsets[-1] == len(ticks) == len(scores) and np.all(lengths <= counts)):
        raise ValueError(f"incorrect event offsets: {name}")
    if not (
        np.array_equal(lengths > 0, nonempty) and np.array_equal(maxima[nonempty], scores[offsets[1:][nonempty] - 1])
    ):
        raise ValueError(f"maxima differ from last records: {name}")
    boundaries = np.ones(max(0, len(ticks) - 1), dtype=bool)
    starts = offsets[:-1][nonempty]
    if len(starts):
        boundaries[starts[1:] - 1] = False
    if np.any(np.diff(ticks)[boundaries] <= 0) or np.any(np.diff(scores)[boundaries] <= 0):
        raise ValueError(f"records do not strictly increase: {name}")
    if (
        np.any(ticks < 1)
        or np.any(ticks > HORIZON)
        or np.any(~np.isfinite(scores))
        or np.any(maxima[~nonempty] != -np.inf)
    ):
        raise ValueError(f"invalid times or scores: {name}")
    data["rows"] = np.repeat(np.arange(expected), lengths)
    return data


def first_times(data, passing):
    first = np.full(len(data["maxima"]), ABSENT, dtype=np.int16)
    np.minimum.at(first, data["rows"][passing], data["ticks"][passing])
    return first


def rank_times(data, bank, quota):
    n = len(bank["maxima"])
    ordered = np.sort(bank["maxima"])
    rank = 1 + n - np.searchsorted(ordered, data["scores"], side="left")
    passing = rank * quota.denominator <= (n + 1) * quota.numerator
    if bank["method"] != "mean32" and len(rank):
        fitted = NativeBank(bank["method"], HORIZON, tuple(ordered.tolist()))
        unique, index = np.unique(data["scores"], return_index=True)
        expected = np.fromiter((fitted.tail_fraction(score) <= quota for score in unique), dtype=bool)
        if not np.array_equal(expected, passing[index]):
            raise ValueError("record decisions disagree with public tail_fraction")
    return first_times(data, passing)


def matched_threshold(maxima, quota):
    desired = quota * len(maxima)
    finite = np.sort(maxima[np.isfinite(maxima)])
    if len(finite) < desired:
        return None
    boundary = float(finite[-ceil(desired)])
    above = int(np.count_nonzero(finite > boundary))
    ties = int(np.count_nonzero(finite == boundary))
    gamma = (desired - above) / ties
    if not (0 <= gamma <= 1 and (above + gamma * ties) / len(maxima) == quota):
        raise ValueError("randomized boundary fails to match the reference rate")
    return boundary, gamma


def binary_outcomes(first):
    released = first <= HORIZON
    found = (first >= ONSET) & released
    return {
        "issued": released,
        "early": first < ONSET,
        "by192": found & (first < ONSET + 192),
        "found": found,
    }


def measures(first):
    binary = binary_outcomes(first)
    delay = np.where(binary["found"], first - ONSET, MISS)
    return {
        **{key: float(np.mean(mask)) for key, mask in binary.items()},
        "delay": float(np.mean(delay)),
        "price": float(np.mean(delay + ALERT_PRICE * binary["issued"])),
    }


def matched_measures(data, threshold, *, intervals=False):
    boundary, gamma = threshold
    first_strict = first_times(data, data["scores"] > boundary)
    first_inclusive = first_times(data, data["scores"] >= boundary)
    strict = measures(first_strict)
    inclusive = measures(first_inclusive)
    mixed = {key: strict[key] + float(gamma) * (inclusive[key] - strict[key]) for key in strict}
    if intervals:
        if gamma in (0, 1):
            mixed["intervals"] = binary_intervals(first_inclusive if gamma else first_strict, 0.025)
        else:
            strict_bounds = binary_intervals(first_strict, 0.0125)
            inclusive_bounds = binary_intervals(first_inclusive, 0.0125)
            mixed["intervals"] = {
                key: tuple(
                    float(1 - gamma) * a + float(gamma) * b
                    for a, b in zip(strict_bounds[key], inclusive_bounds[key], strict=True)
                )
                for key in strict_bounds
            }
    return mixed


def cp_bounds(k, n, alpha):
    lower = float(beta.ppf(alpha, k, n - k + 1)) if k else 0.0
    upper = float(beta.ppf(1 - alpha, k + 1, n - k)) if k < n else 1.0
    return lower, upper


def binary_intervals(first, tail_probability):
    return {
        key: cp_bounds(int(np.count_nonzero(mask)), len(first), tail_probability)
        for key, mask in binary_outcomes(first).items()
    }


def null_rank_summary(times, quota):
    n = len(times)
    k = int(np.count_nonzero(times <= HORIZON))
    lower, upper = cp_bounds(k, n, 0.05)
    verdict = "прошёл" if upper <= quota else "превышен" if lower > quota else "не определён"
    return {"k": k, "n": n, "interval": cp_bounds(k, n, 0.025), "lower": lower, "upper": upper, "verdict": verdict}


def evaluate(output, status):
    if status["state"] != "complete" or status["pilot"] or len(status["cells"]) != 40:
        raise ValueError("the registered full run is incomplete")
    if source_hashes() != status["source_sha256"]:
        raise ValueError("the registered code or protocol has changed")
    results = []
    paired_inputs = {}
    for seed in SEEDS:
        for method in METHODS:
            data = {}
            for cohort in COHORTS:
                cell_name = f"{seed}-{cohort}-{method}.npz"
                hashes = status["cells"][cell_name]["paired_input_sha256"]
                if paired_inputs.setdefault((seed, cohort), hashes) != hashes:
                    raise ValueError("methods use different inputs for the same cohort")
                data[cohort] = load_cell(output, status, seed, cohort, method)
            if any(set(paired_inputs[seed, cohort]) & set(paired_inputs[seed, "bank"]) for cohort in COHORTS[1:]):
                raise ValueError("repeated bank inputs in evaluation")
            bank = data["bank"]
            bank["method"] = method
            flag_counts = data["null"]["counts"]
            raw_n = len(flag_counts)
            raw_k = int(np.count_nonzero(flag_counts))
            row = {
                "seed": seed,
                "method": method,
                "raw": {
                    "k": raw_k,
                    "n": raw_n,
                    "interval": cp_bounds(raw_k, raw_n, 0.025),
                    "mean_events": float(np.mean(flag_counts)),
                    "cpu_us": float(data["null"]["cpu_seconds"]) * 1e6 / raw_n,
                    "bank_cpu_seconds": float(bank["cpu_seconds"]),
                    "alternatives": {
                        cohort: measures(first_times(data[cohort], np.ones(len(data[cohort]["ticks"]), dtype=bool)))
                        for cohort in ALTERNATIVES
                    },
                },
                "quotas": {},
            }
            for fleet, quota in QUOTAS.items():
                threshold = matched_threshold(bank["maxima"], quota)
                ranked = {cohort: rank_times(data[cohort], bank, quota) for cohort in COHORTS[1:]}
                matched = None
                if threshold is not None:
                    held_out = matched_measures(data["null"], threshold, intervals=True)
                    matched = {
                        "boundary": threshold[0],
                        "gamma": str(threshold[1]),
                        "bank_rate": matched_measures(bank, threshold)["issued"],
                        "null_rate": held_out["issued"],
                        "null_interval": held_out["intervals"]["issued"],
                        "alternatives": {
                            cohort: matched_measures(data[cohort], threshold, intervals=True) for cohort in ALTERNATIVES
                        },
                    }
                    if not np.isclose(matched["bank_rate"], float(quota), rtol=0, atol=1e-14):
                        raise ValueError("diagnostic event decisions do not reproduce the target rate")
                threshold_on_null = matched_threshold(data["null"]["maxima"], quota)
                matched_on_null = None
                if threshold_on_null is not None:
                    achieved = matched_measures(data["null"], threshold_on_null)["issued"]
                    if not np.isclose(achieved, float(quota), rtol=0, atol=1e-14):
                        raise ValueError("diagnostic event decisions do not equal the target on the test null")
                    matched_on_null = {
                        "boundary": threshold_on_null[0],
                        "gamma": str(threshold_on_null[1]),
                        "null_rate": achieved,
                        "alternatives": {
                            cohort: matched_measures(data[cohort], threshold_on_null, intervals=True)
                            for cohort in ALTERNATIVES
                        },
                    }
                row["quotas"][str(fleet)] = {
                    "rank": null_rank_summary(ranked["null"], quota),
                    "alternatives": {cohort: measures(ranked[cohort]) for cohort in ALTERNATIVES},
                    "bank_with_event": int(np.count_nonzero(bank["counts"])),
                    "matched": matched,
                    "matched_on_null": matched_on_null,
                }
            results.append(row)
    return results


def percent(value, digits=2):
    return f"{value:.{digits}%}".replace(".", ",")


def decimal(value, digits=2):
    return f"{value:.{digits}f}".replace(".", ",")


def cp_text(interval, digits=3):
    return "–".join(percent(edge, digits) for edge in interval)


def estimate_text(estimate, interval, digits):
    return f"{percent(estimate, digits)} [{cp_text(interval, digits)}]"


def matched_range(results, fleet):
    rates = [cell["null_rate"] for row in results if (cell := row["quotas"][str(fleet)]["matched"]) is not None]
    return cp_text((min(rates), max(rates)), 4)


def method_rows(results, method):
    return [row for row in results if row["method"] == method]


def comparison_summary(results, field):
    baseline = {row["seed"]: row for row in method_rows(results, "mean32")}
    comparisons = []
    for method in METHODS[:-1]:
        method_results = method_rows(results, method)
        for cohort, label in ALTERNATIVES.items():
            differences = []
            for row in method_results:
                matched = row["quotas"]["10"][field]
                if matched is None:
                    break
                mean = baseline[row["seed"]]["quotas"]["10"][field]["alternatives"][cohort]
                result = matched["alternatives"][cohort]
                differences.append((result["found"] - mean["found"], result["delay"] - mean["delay"]))
            if len(differences) != len(SEEDS):
                state = "квота недостижима"
            elif all(power >= -0.02 and delay <= -10 for power, delay in differences):
                state = "критерий выполнен"
            else:
                state = "критерий не выполнен"
            values = " / ".join(
                f"{decimal(100 * power, 1)} п.п.; {decimal(delay, 1)} ч" for power, delay in differences
            )
            comparisons.append(f"| {LABELS[method]} | {label} | {values or '—'} | {state} |")
    return comparisons


def report(results, status, output):
    replay = status.get("equivalent_replay")
    finished_at = replay["original_finished_at"] if replay else status["updated_at"]
    lines = [
        "# E212. Штатные флаги и сравнение при порогах, выровненных на опоре",
        "",
        (
            "Проверены ADWIN, DDM и Page–Hinkley из River 0.26.1 на iid бинарных потерях, два независимых банка и по "
            "40 000 новых нулевых путей на банк. Средняя-32 оценивает каждое полное скользящее окно. "
            "Каждый адрес может выдать одну заявку за 720 тактов. [Протокол](../README.md) · "
            "[Манифест](../results/status.json) · [Числовые сводки](metrics.json)"
        ),
        "",
        (
            f"При порогах из опоры доли ложных заявок на новом нуле составили {matched_range(results, 10)} при "
            f"q=0,005 и {matched_range(results, 100)} при q=0,0005. Строгое равенство на новом нуле этим "
            "сравнением не установлено. DDM и Page–Hinkley уступили средней-32 по доле обнаружений и задержке "
            "в обоих сидах при порогах из опоры и при дополнительном выравнивании на проверочном пуле. "
            "У штатного ADWIN не было нулевых флагов, поэтому сравнение для него при обеих квотах недостижимо."
        ),
        "",
        "![Штатный и ранговый уровень на новом нуле, обнаружение и задержка при порогах из опоры](comparison.png)",
        "",
        (
            "На верхних панелях показан новый нуль, на нижних — альтернативы при порогах из опоры для q=0,005. "
            "Вертикальные отрезки справа вверху и слева внизу — 95%-е доверительные интервалы для каждой оценки."
        ),
        "",
        "## Штатная нагрузка",
        "",
        (
            "На нуле `E[V]=K × Pr(не менее одного флага)` для штатного правила. CPU на путь включает поштучное "
            "воспроизведение River, вычисление балла на флагах, сбор рекордов и упаковку результата. "
            "Опорное время даёт суммарное CPU-время на 20 000 путей. Для средней использован пакет NumPy, а окно считается "
            "кандидатом каждый раз после 32-го такта. Время подготовки псевдослучайных данных и ввод-вывод исключены. "
            "Раздельного замера CPU штатного детектора без оценки балла в этом прогоне нет."
        ),
        "",
        "| Сид | Метод | Пути с флагом / 40 000 | 95% ДИ доли | Кандидатов на путь | E[V], K=10 | мкс/путь | Опора, CPU с |",
        "| --- | --- | ---: | --- | ---: | ---: | ---: | ---: |",
    ]
    for row in results:
        raw = row["raw"]
        lines.append(
            f"| {row['seed']} | {LABELS[row['method']]} | {raw['k']} | {cp_text(raw['interval'])} | "
            f"{decimal(raw['mean_events'], 3)} | {decimal(10 * raw['k'] / raw['n'], 5)} | "
            f"{decimal(raw['cpu_us'], 1)} | {decimal(raw['bank_cpu_seconds'], 1)} |"
        )
    for fleet, quota in QUOTAS.items():
        lines += [
            "",
            f"## Независимая проверка ранга, K={fleet}",
            "",
            (
                f"Адресная квота {percent(float(quota), 3)}. Границы Клоппера–Пирсона относятся к новым путям при "
                "замороженной опоре. Двусторонний интервал указан для доли, верхняя односторонняя граница — для `E[V]`."
            ),
            "",
            "| Сид | Метод | Заявки / 40 000 | 95% ДИ доли | Верхняя 95% граница E[V] | Вердикт |",
            "| --- | --- | ---: | --- | ---: | --- |",
        ]
        for row in results:
            rank = row["quotas"][str(fleet)]["rank"]
            lines.append(
                f"| {row['seed']} | {LABELS[row['method']]} | {rank['k']} | {cp_text(rank['interval'], 4)} | "
                f"{decimal(fleet * rank['upper'], 5)} | {rank['verdict']} |"
            )
        accepted = [
            LABELS[method]
            for method in METHODS
            if all(row["quotas"][str(fleet)]["rank"]["verdict"] == "прошёл" for row in method_rows(results, method))
        ]
        lines += [
            "",
            f"На обоих банках критерий прошли {', '.join(accepted)}."
            if accepted
            else "Ни один метод не прошёл критерий на обоих банках.",
        ]
    for fleet, quota in QUOTAS.items():
        lines += [
            "",
            f"## Эмпирическое выравнивание при q={percent(float(quota), 3)}",
            "",
            (
                "На опоре достижимые методы имеют одинаковую долю ожидаемых заявок. При равном балле используется одна "
                "монета на путь, результаты ниже усреднены по её исходам. Проверочный нуль идёт с замороженными порогами. "
                "Разброс проверочных долей ограничивает выводы о равенстве популяционных уровней."
            ),
            "",
            "| Сид | Метод | Пути с кандидатом / 20 000 | Балл | γ | Доля на опоре | Новый нуль [95% ДИ] | Отношение к q |",
            "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
        for row in results:
            cell = row["quotas"][str(fleet)]
            matched = cell["matched"]
            text = (
                f"{decimal(matched['boundary'], 6)} | {matched['gamma']} | {percent(matched['bank_rate'], 3)} | "
                f"{estimate_text(matched['null_rate'], matched['null_interval'], 4)} | "
                f"{decimal(matched['null_rate'] / float(quota), 3)}"
                if matched
                else "недостижимо | — | — | — | —"
            )
            lines.append(f"| {row['seed']} | {LABELS[row['method']]} | {cell['bank_with_event']} | {text} |")
    lines += [
        "",
        "## Ложная заявка и обнаружение при порогах из опоры",
        "",
        (
            "Каждая строка сопоставляет новый нуль и независимую альтернативу при одном пороге и одной вероятности "
            "принятия равного балла γ. Для каждой доли при 0 < γ < 1 берём 97,5%-е двусторонние интервалы "
            "Клоппера–Пирсона для строгого и нестрогого порогов и взвешиваем их границы с весами 1−γ и γ. "
            "По неравенству Бонферрони смешанный интервал для одной доли имеет покрытие не менее 95% условно "
            "на пороге и γ. При γ=0 или γ=1 используем обычный 95%-й интервал. Покрытие всей таблицы не заявляется."
        ),
        "",
        "| K | Сид | Метод | Изменение | Ложная заявка [95% ДИ] | За 192 ч [95% ДИ] | До конца [95% ДИ] |",
        "| ---: | --- | --- | --- | ---: | ---: | ---: |",
    ]
    for fleet in QUOTAS:
        for row in results:
            matched = row["quotas"][str(fleet)]["matched"]
            if matched is None:
                continue
            false_alert = estimate_text(matched["null_rate"], matched["null_interval"], 4)
            for cohort, label in ALTERNATIVES.items():
                alt = matched["alternatives"][cohort]
                timely = estimate_text(alt["by192"], alt["intervals"]["by192"], 2)
                found = estimate_text(alt["found"], alt["intervals"]["found"], 2)
                lines.append(
                    f"| {fleet} | {row['seed']} | {LABELS[row['method']]} | {label} | {false_alert} | {timely} | {found} |"
                )
    lines += [
        "",
        "## Обнаружение и цена для K=10",
        "",
        (
            "В каждой строке 4 000 путей. Задержка включает штраф 480 ч за пропуск или преждевременную заявку. "
            "Цена добавляет 24 условные единицы за первую заявку, на нуле цена на парк равна `24 E[V]`. "
            "Режим `raw` использует штатный уровень, `ранг` сравнивает ранг с квотой, `ROC` использует выровненную опору. "
            "Отсутствующие строки ROC соответствуют недостижимой квоте."
        ),
        "",
        "| Сид | Сценарий | Метод | Режим | Рано | За 192 ч | До конца | Задержка, ч | Цена |",
        "| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for cohort, label in ALTERNATIVES.items():
        for row in results:
            cell = row["quotas"]["10"]
            regimes = {"ранг": cell["alternatives"]}
            if row["method"] != "mean32":
                regimes["raw"] = row["raw"]["alternatives"]
            if cell["matched"]:
                regimes["ROC"] = cell["matched"]["alternatives"]
            for regime, measures_by_cohort in regimes.items():
                stats = measures_by_cohort[cohort]
                lines.append(
                    f"| {row['seed']} | {label} | {LABELS[row['method']]} | {regime} | {percent(stats['early'])} | "
                    f"{percent(stats['by192'])} | {percent(stats['found'])} | {decimal(stats['delay'], 1)} | "
                    f"{decimal(stats['price'], 1)} |"
                )
    lines += [
        "",
        "## Критерий преимущества и границы результата",
        "",
        (
            "Описательные разности приведены относительно средней-32 при q=0,005 на опоре. Для каждого сида сначала "
            "разность долей обнаружения до конца, затем разность средних штрафных задержек. Отрицательная разность "
            "задержек означает выигрыш. Фактические уровни на новом нуле приведены в таблице с интервалами."
        ),
        "",
        "| Метод | Сценарий | Сид 21201 / сид 21202 | Вердикт по альтернативе |",
        "| --- | --- | --- | --- |",
        *comparison_summary(results, "matched"),
        "",
        "### Дополнительная диагностика при равенстве на проверочном нуле",
        "",
        (
            "После основного расчёта заново выровняли пороги на фактических 40 000 нулевых путей каждого сида, "
            "поскольку при порогах из опоры проверочные доли различались. Это эмпирический ROC на проверочном пуле. "
            "Альтернативы независимы от него, интервалы обнаружения записаны в числовых сводках. "
            "Для выбранных на этом пуле порогов нет новой оценки уровня. Проверка точного ранга выше использует исходный банк."
        ),
        "",
        "| Сид | Метод | q=0,005, порог; γ | q=0,0005, порог; γ |",
        "| --- | --- | --- | --- |",
    ]
    for row in results:
        thresholds = []
        for fleet in QUOTAS:
            matched = row["quotas"][str(fleet)]["matched_on_null"]
            thresholds.append(f"{decimal(matched['boundary'], 6)}; {matched['gamma']}" if matched else "недостижимо")
        lines.append(f"| {row['seed']} | {LABELS[row['method']]} | {' | '.join(thresholds)} |")
    lines += [
        "",
        "| Метод | Сценарий | Сид 21201 / сид 21202, q=0,005 | Вердикт по альтернативе |",
        "| --- | --- | --- | --- |",
        *comparison_summary(results, "matched_on_null"),
        "",
        (
            "Выводы ограничены независимым Bernoulli(0,15) и заданными альтернативами. Для переноса нужны полные "
            "периоды с обоснованной сопоставимостью нуля. Редкость флага и доказательство роста условного риска — разные "
            "утверждения. Проверка повторных выпусков и эксплуатационной процедуры r-LOND в этот опыт не входит."
        ),
        "",
        "## Воспроизводимость",
        "",
        (
            f"Исходный расчёт начался {status['started_at']} и завершился {finished_at}. "
            "Пилот дал 16 файлов. На 144 путях максимум сверили с публичным `NativeBank.fit`, "
            "в итоговом расчёте проверили хеши всех 40 ячеек и соответствие решений `tail_fraction`."
        ),
        "",
    ]
    if replay:
        lines += [
            (
                "После уточнения валидации входов во временной копии повторили пилот и полный расчёт. Массивы численных "
                "выходов побайтно совпали во всех 16 пилотных и 40 основных ячейках. Время CPU в отчёте взято из "
                "исходных файлов. [Первоначальный манифест](../results/initial-status.json) · "
                "[Первоначальный отчёт](initial-REPORT.md) · [Первоначальный рисунок](initial-comparison.png) · "
                "[Первоначальные оценки](initial-metrics.json)"
            ),
            "",
        ]
    lines += [
        "Зарегистрированный расчёт выполнен по протоколу. Повторное эмпирическое выравнивание добавлено после него.",
        "",
        "```powershell",
        "& '.venv/Scripts/python.exe' -X utf8 'experiments/E212-native-rate/run.py' --verify",
        "& '.venv/Scripts/python.exe' -X utf8 'experiments/E212-native-rate/run.py' --pilot --verify",
        "& '.venv/Scripts/python.exe' -X utf8 'experiments/E212-native-rate/summarize.py'",
        "```",
    ]
    (output / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def plot(results, output):
    figure, grid = plt.subplots(2, 2, figsize=(11.5, 7.3), layout="constrained")
    raw_axis, rank_axis, power_axis, delay_axis = grid.flat
    for index, (method, color) in enumerate(zip(METHODS, COLORS, strict=True)):
        rows = method_rows(results, method)
        for j, row in enumerate(rows):
            xpos = index + (-0.08 if j == 0 else 0.08)
            raw = row["raw"]
            if method != "mean32":
                raw_axis.scatter(xpos, 10 * raw["k"] / raw["n"], color=color, marker=("o" if j == 0 else "s"))
            rank = row["quotas"]["10"]["rank"]
            lo, hi = rank["interval"]
            estimate = rank["k"] / rank["n"]
            rank_axis.errorbar(
                xpos,
                10 * estimate,
                yerr=[[10 * (estimate - lo)], [10 * (hi - estimate)]],
                fmt=("o" if j == 0 else "s"),
                color=color,
                capsize=3,
            )
            matched = row["quotas"]["10"]["matched"]
            if matched:
                for k, cohort in enumerate(ALTERNATIVES):
                    xpos = k + (index - 1.5) * 0.14 + (-0.025 if j == 0 else 0.025)
                    marks = matched["alternatives"][cohort]
                    by192 = marks["by192"]
                    lo, hi = marks["intervals"]["by192"]
                    power_axis.errorbar(
                        xpos,
                        100 * by192,
                        yerr=[[100 * (by192 - lo)], [100 * (hi - by192)]],
                        fmt=("o" if j == 0 else "s"),
                        color=color,
                        capsize=2,
                    )
                    delay_axis.scatter(xpos, marks["delay"], color=color, marker=("o" if j == 0 else "s"))
    for axis, title in ((raw_axis, "Штатные три детектора"), (rank_axis, "Ранг на новом нуле")):
        axis.set_title(title)
        axis.set_ylabel("Ожидаемое число заявок на 10 адресов")
        axis.axhline(0.05, color="0.45", linestyle="--", linewidth=1)
    raw_axis.set_yscale("symlog", linthresh=0.005)
    raw_axis.set_ylim(-0.00035, 8)
    raw_axis.set_yticks(
        [0, 0.01, 0.05, 0.1, 1, 5],
        ["0", "0,01", "0,05", "0,1", "1", "5"],
    )
    raw_axis.set_xticks(range(3), [LABELS[m] for m in METHODS[:3]])
    raw_axis.set_xlim(-0.45, 2.45)
    rank_axis.set_xticks(range(len(METHODS)), [LABELS[m] for m in METHODS])
    power_axis.set_title("Обнаружения за 192 ч · пороги из опоры")
    power_axis.set_ylabel("Процент изменённых путей")
    power_axis.set_ylim(-3, 103)
    delay_axis.set_title("Задержка на всех путях · пороги из опоры")
    delay_axis.set_ylabel("Часы со штрафом за пропуск")
    for axis in (power_axis, delay_axis):
        axis.set_xticks(range(len(ALTERNATIVES)), list(ALTERNATIVES.values()))
        for method, color in zip(METHODS, COLORS, strict=True):
            if any(row["quotas"]["10"]["matched"] for row in method_rows(results, method)):
                axis.scatter([], [], color=color, label=LABELS[method])
        axis.legend(frameon=False, loc="best", fontsize=8)
    for axis in grid.flat:
        axis.grid(axis="y", alpha=0.2)
        axis.spines[["right", "top"]].set_visible(False)
    figure.suptitle(
        "720 тактов · K=10 · круг 21201, квадрат 21202\n"
        f"Пороги нижних панелей дают 0,500% на опоре и {matched_range(results, 10)} на новом нуле",
        fontsize=12,
    )
    figure.savefig(output / "comparison.png", dpi=160)
    plt.close(figure)


def main():
    results_root = HERE / "results"
    status = json.loads((results_root / "status.json").read_text(encoding="utf-8"))
    results = evaluate(results_root, status)
    output = HERE / "report"
    output.mkdir(exist_ok=True)
    (output / "metrics.json").write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    report(results, status, output)
    plot(results, output)


if __name__ == "__main__":
    main()

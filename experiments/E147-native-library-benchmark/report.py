"""Render a deterministic, results-only E147 Markdown report.

This module never launches an audit, imports native libraries, or recomputes a
score.  It only reads artifacts previously written by ``benchmark.py``.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
METHOD_ORDER = ("native_upper", "period_rank", "simple_threshold", "bates_simes", "wilks", "model_replay")
SCOPE_ORDER = ("native", "all_chunks", "native_flags")


def read_json(path: Path) -> Any:
    with path.open(encoding="utf-8") as stream:
        return json.load(stream)


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def number(value: str) -> float:
    return float(value)


def integer(value: str) -> int:
    return int(value)


def text(value: object) -> str:
    return str(value).replace("|", r"\|").replace("\n", " ")


def rendered_number(value: float, digits: int = 6) -> str:
    if math.isinf(value):
        return "∞" if value > 0 else "−∞"
    return f"{value:.{digits}g}"


def min_median_max(values: list[float]) -> str:
    return " / ".join(rendered_number(value) for value in (min(values), statistics.median(values), max(values)))


def table(headers: tuple[str, ...], rows: list[tuple[object, ...]]) -> list[str]:
    if any(len(row) != len(headers) for row in rows):
        raise ValueError("table headers and row widths differ")
    rendered = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    rendered.extend("| " + " | ".join(text(value) for value in row) + " |" for row in rows)
    return rendered


def receipt_status(receipt: dict[str, Any]) -> tuple[bool, str]:
    state = str(receipt.get("state", "unknown"))
    if state == "complete":
        return True, "Завершённый расчёт: receipt имеет состояние `complete`."
    if state == "STOP":
        reason = receipt.get("reason", "причина не записана")
        return (
            False,
            f"Расчёт остановлен (`STOP`): {reason}. Ни одна частичная таблица не трактуется как завершённый audit.",
        )
    return (
        False,
        f"Расчёт не завершён: receipt имеет состояние `{state}`. Ни одна таблица не трактуется как завершённый audit.",
    )


def ordinary_equivalence(rows: list[dict[str, str]]) -> None:
    """Assert every ordinary rank outcome equals its simple-threshold twin."""
    keys = ("cohort", "law", "detector", "scope", "m", "bank", "K", "scenario")
    comparable = [row for row in rows if row["method"] in {"period_rank", "simple_threshold"}]
    grouped: dict[tuple[str, ...], dict[str, dict[str, str]]] = defaultdict(dict)
    for row in comparable:
        grouped[tuple(row[key] for key in keys)][row["method"]] = row
    if not grouped:
        raise ValueError("no ordinary/simple-threshold rows found")
    ignored = {"method"}
    for key, pair in grouped.items():
        if set(pair) != {"period_rank", "simple_threshold"}:
            raise AssertionError(f"missing ordinary/simple counterpart for {key}")
        left, right = pair["period_rank"], pair["simple_threshold"]
        if {name: value for name, value in left.items() if name not in ignored} != {
            name: value for name, value in right.items() if name not in ignored
        }:
            raise AssertionError(f"ordinary rank and simple threshold differ for {key}")


def risk_rows(rows: list[dict[str, str]]) -> list[tuple[object, ...]]:
    selected = [
        row
        for row in rows
        if row["scenario"] == "null"
        and (
            (row["method"] == "native_upper" and row["scope"] == "native")
            or (integer(row["m"]) == 1999 and row["scope"] in {"all_chunks", "native_flags"})
        )
    ]
    groups: dict[tuple[str, str, str, str, str], list[dict[str, str]]] = defaultdict(list)
    for row in selected:
        groups[(row["law"], row["detector"], row["K"], row["scope"], row["method"])].append(row)
    result = []
    for key in sorted(
        groups,
        key=lambda item: (item[0], item[1], int(item[2]), SCOPE_ORDER.index(item[3]), METHOD_ORDER.index(item[4])),
    ):
        values = groups[key]
        decisions = {
            status: sum(row["fixed_bank_status"] == status for row in values)
            for status in ("within_fixed_bank_bound", "above_fixed_bank_bound", "inconclusive")
        }
        result.append(
            (
                *key,
                len(values),
                min_median_max([number(row["rate"]) for row in values]),
                min_median_max([number(row["EV_homogeneous"]) for row in values]),
                min_median_max([number(row["EV_upper95"]) for row in values]),
                f"{decisions['within_fixed_bank_bound']} / {decisions['above_fixed_bank_bound']} / {decisions['inconclusive']}",
            )
        )
    return result


def grid_rows(rows: list[dict[str, str]]) -> list[tuple[object, ...]]:
    groups: dict[tuple[str, str, str, str], list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        if (
            row["scenario"] == "null"
            and row["method"] != "native_upper"
            and row["scope"] in {"all_chunks", "native_flags"}
        ):
            groups[(row["K"], row["scope"], row["m"], row["method"])].append(row)
    result = []
    for key in sorted(groups, key=lambda item: (int(item[0]), item[1], int(item[2]), METHOD_ORDER.index(item[3]))):
        values = groups[key]
        floors = sorted({row["grid_floor"] for row in values})
        reachable = sorted({row["reachable_grid"] for row in values})
        decisions = sorted({row["decision_status"] for row in values})
        result.append(
            (*key, ", ".join(floors) or "not a p-scale", ", ".join(reachable) or "not a p-scale", ", ".join(decisions))
        )
    return result


def alternative_rows(rows: list[dict[str, str]]) -> list[tuple[object, ...]]:
    """Describe repeated bank evaluations; do not turn them into pooled trials."""
    groups: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        if row["scenario"] != "null" and row["m"] == "1999":
            groups[(row["method"], row["scenario"])].append(row)
    result = []
    for key in sorted(groups, key=lambda item: (METHOD_ORDER.index(item[0]), item[1])):
        values = groups[key]
        result.append(
            (
                *key,
                len(values),
                min_median_max([integer(row["early"]) / integer(row["n"]) for row in values]),
                min_median_max([integer(row["post_change"]) / integer(row["n"]) for row in values]),
            )
        )
    return result


def panel_rows(results: Path) -> list[tuple[object, ...]]:
    result = []
    for path in sorted(results.glob("panels-*.csv")):
        for row in read_csv(path):
            result.append(
                (
                    row["cohort"],
                    row["K"],
                    row["fraction"],
                    row["detector"],
                    row["scope"],
                    row["method"],
                    row["mean_false_addresses"],
                    f"[{row['panel_mean_lower95_normal_descriptive']}; {row['panel_mean_upper95_normal_descriptive']}]",
                )
            )
    return sorted(result, key=lambda item: (int(item[0]), int(item[1]), float(item[2]), item[3], item[4], item[5]))


def cost_rows(results: Path, config: dict[str, Any]) -> list[tuple[object, ...]]:
    if not list(results.glob("cost-*.json")):
        return []
    banks = int(config["banks"])
    largest_bank = int(max(config["sizes"]))
    model_paths = int(config["model_paths"])
    result = []
    for path in sorted(results.glob("cost-*.json")):
        value = read_json(path)
        result.append(
            (
                value["cohort"],
                value["law"],
                banks * largest_bank,
                f"{banks} × {model_paths} = {banks * model_paths}",
                rendered_number(float(value["bank_and_model_kernel_seconds"])),
                rendered_number(float(value["audit_and_alternative_kernel_seconds"])),
            )
        )
    return result


def native_two_sided_rows(rows: list[dict[str, str]]) -> list[tuple[object, ...]]:
    selected = [row for row in rows if row["scenario"] == "null" and row["method"] == "native_two_sided"]
    groups: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
    for row in selected:
        groups[(row["law"], row["K"])].append(row)
    return [
        (*key, len(values), min_median_max([number(row["EV_homogeneous"]) for row in values]))
        for key, values in sorted(groups.items(), key=lambda item: (item[0][0], int(item[0][1])))
    ]


def executive_summary(rows: list[dict[str, str]]) -> list[str]:
    if not rows:
        return ["Сводка недоступна: нет rates-*.csv."]
    model = [
        row
        for row in rows
        if row["scenario"] == "null"
        and row["method"] == "model_replay"
        and row["m"] == "1999"
        and row["K"] == "10"
        and row["scope"] == "all_chunks"
    ]
    ar_t3 = [row for row in model if row["law"] == "ar_t3"]
    garch = [row for row in model if row["law"] == "garch"]
    lines = [
        "- Ordinary rank и эквивалентный простой порог совпали во всех сохранённых outcomes (проверено assertion при построении отчёта)."
    ]
    for law, values in (("AR-t3", ar_t3), ("GARCH", garch)):
        by_detector: dict[str, list[dict[str, str]]] = defaultdict(list)
        for row in values:
            by_detector[row["detector"]].append(row)
        parts = [
            f"{detector}: {rendered_number(statistics.median([number(row['EV_homogeneous']) for row in group]))}"
            for detector, group in sorted(by_detector.items())
        ]
        if parts:
            lines.append(
                f"- model replay, K=10, {law}: медианные E[V] по 32 bank/cohort ячейкам all_chunks — {'; '.join(parts)}; это не демонстрирует robustness."
            )
    unreachable = [
        row
        for row in rows
        if row["scenario"] == "null"
        and row["K"] == "100"
        and row["m"] == "1999"
        and row["method"] in {"bates_simes", "wilks"}
        and row["decision_status"] == "unreachable"
    ]
    if unreachable:
        lines.append(
            "- При K=100, m=1999 Bates–Simes/Wilks имеют недостижимые ячейки; их нулевой риск — abstention, а не свидетельство успеха."
        )
    return lines


def command_lines(receipt: dict[str, Any], results: Path) -> list[str]:
    freeze = read_json(results / "freeze.json") if (results / "freeze.json").exists() else {}
    command = freeze.get("command")
    log = ROOT / "report" / "COMMANDS.md"
    lines = []
    if command is not None:
        lines.extend(["**Команда из freeze.json**", "```text", text(command), "```"])
    else:
        lines.append("В freeze.json нет команды запуска.")
    if log.exists():
        lines.append("[Точные команды и сохранённый вывод проверок](COMMANDS.md).")
    else:
        lines.append("`report/COMMANDS.md` отсутствует; stdout/stderr не подставляется.")
    return lines


def supplement_lines() -> list[str]:
    lines = [
        "## Техническое исправление архивной проверки",
        "",
        "Исходный real-development проверял первые четыре календарных окна вместо четырёх eligible окон E05. Supplement v1 остановился: массив (4,1,2) сравнивался с (4,2) с ошибочным broadcasting между разными окнами. Отдельно исправлена ось actual Nanny alert. [Старый STOP](../supplemental/development-eligible-receipt.json) сохранён; синтетический расчёт не повторялся.",
    ]
    path = ROOT / "supplemental-v2" / "development-eligible-receipt.json"
    if path.exists():
        value = read_json(path)
        lines.append(
            f"Correction v2: **{value['state']}**. [Receipt](../supplemental-v2/development-eligible-receipt.json)."
        )
        if value["state"] == "complete":
            lines.append(
                "Все 12 ранее открытых eligible окон E05 совпали по API/kernel/сохранённым E05 scores с допуском 1e-12; actual Nanny alerts проверены. [Подробности](../supplemental-v2/development-eligible.json). Это технический replay разработки, не независимый штатный аудит."
            )
    else:
        lines.append("Correction v2 не завершён; совпадение 12 eligible окон не заявляется.")
    lines.extend(
        [
            "",
            "Уточнение фактически выполненного AR-t3: innovation_sd=sqrt(1-0,7²), дисперсия инноваций 0,51, стационарная дисперсия AR равна 1. Формулировка протокола об инновациях единичной дисперсии неточна. Замороженные код/протокол/результаты задним числом не менялись.",
            "",
        ]
    )
    return lines


def render(results: Path) -> str:
    receipt_path = results / "run-receipt.json"
    if not receipt_path.exists():
        raise FileNotFoundError(f"missing receipt: {receipt_path}")
    receipt = read_json(receipt_path)
    complete, status = receipt_status(receipt)
    config = receipt.get("config") or (
        read_json(results / "freeze.json").get("config") if (results / "freeze.json").exists() else None
    )
    if not isinstance(config, dict):
        config = {}

    rate_files = sorted(results.glob("rates-*.csv"))
    rates = [row for path in rate_files for row in read_csv(path)]
    if rates:
        ordinary_equivalence(rates)

    lines = [
        "# E147 — готовые библиотеки, p-value и цена калибровки",
        "",
        "## Статус",
        "",
        status,
        "",
        "## Главные выводы",
        "",
        *(executive_summary(rates) if complete else ["Частичные таблицы не являются завершённым сравнением."]),
        "",
        "### Связь с прежним сравнением",
        "",
        "- [E05A](../../E05-fleet-policies/report/EXTERNAL-REPLAY.md): реальные API на промышленной истории разработки, proxy-null не равен подтверждённым ложным тревогам.",
        "- [E05E](../../E05-fleet-policies/report/MATCHED-BENCHMARK.md): разные скоры при близком фактическом уровне на известном генераторе; не эффект нынешней надстройки.",
        "- E147: тот же W1/MAE score, native rule и несколько калибраторов. Нет дополнительной дискриминации от монотонного p-преобразования.",
        "- [Короткий общий разбор](../../../docs/reports/native-score-comparison.md).",
        "",
        "Отчёт детерминированно построен только из сохранённых CSV/JSON. Он не запускает симуляции, API или пересчёт score.",
        "",
        "## Версии и API parity",
        "",
    ]
    parity_path = results / "parity" / "parity.json"
    if parity_path.exists():
        parity = read_json(parity_path)
        versions = sorted({json.dumps(row.get("versions", {}), sort_keys=True) for row in parity})
        lines.extend([f"Фактические версии из parity: `{'; '.join(versions)}`."])
        lines.extend(
            table(
                ("cohort", "law", "max error", "native versions"),
                [
                    (row["cohort"], row["law"], row["max_error"], json.dumps(row["versions"], sort_keys=True))
                    for row in parity
                ],
            )
        )
    else:
        lines.append("Parity-артефакт отсутствует; фактические версии native API не заявляются.")

    lines.extend(["", "## Runtime и архивный блок", ""])
    if complete:
        lines.append(
            f"В receipt записано compute_seconds={rendered_number(float(receipt.get('compute_seconds', math.nan)))}."
        )
    else:
        lines.append("Завершённый runtime не заявляется, так как receipt не имеет состояния `complete`.")
    lines.append(
        "Архивный блок относится только к development-проверке открытых E05E окон; он не является полевой валидацией и не интерпретируется как будущая или IID-проверка."
    )

    lines.extend(["", "## Риск на null", ""])
    if rates:
        lines.append(
            "min / median / max — описательные значения отдельных bank×cohort ячеек; CP интервалы не объединяются и не pool-ятся."
        )
        lines.extend(
            table(
                (
                    "law",
                    "detector",
                    "K",
                    "scope",
                    "method",
                    "cells",
                    "p min/median/max",
                    "E[V] min/median/max",
                    "upper95 E[V] min/median/max",
                    "within/above/inconclusive",
                ),
                risk_rows(rates),
            )
        )
    else:
        lines.append("Файлы rates-*.csv отсутствуют; риск не заявляется.")

    lines.extend(["", "## Grid floors и недоразрешение", ""])
    if rates:
        lines.append(
            "`reachable_grid=False` означает недостижимость заданного q на соответствующей дискретной шкале; хвост не интерполируется."
        )
        lines.extend(
            table(("K", "scope", "m", "method", "grid floor", "reachable grid", "decision status"), grid_rows(rates))
        )
    else:
        lines.append("Нет таблиц для grid floors.")

    lines.extend(["", "## Альтернативы", ""])
    if rates:
        lines.append(
            "Ранние и post-change адреса приведены как счётчики записанных outcome. Вывод о превосходстве методов не делается: при различающемся фактическом риске он недопустим, а монотонные rank/threshold правила одного score не дают дополнительной дискриминации."
        )
        lines.extend(
            table(
                (
                    "method",
                    "alternative",
                    "evaluated cells",
                    "early rate min/median/max",
                    "post-change rate min/median/max",
                ),
                alternative_rows(rates),
            )
        )
    else:
        lines.append("Нет таблиц альтернатив.")

    lines.extend(["", "## Панели", ""])
    panels = panel_rows(results)
    if panels:
        lines.append("Интервалы для среднего V — normal descriptive по панелям, не биномиальные интервалы по адресам.")
        lines.extend(
            table(
                (
                    "cohort",
                    "K",
                    "changed fraction",
                    "detector",
                    "scope",
                    "method",
                    "mean V",
                    "descriptive normal 95% interval",
                ),
                panels,
            )
        )
    else:
        lines.append("Артефакты panels-*.csv отсутствуют.")

    lines.extend(["", "## Стоимость", ""])
    costs = cost_rows(results, config)
    if costs:
        lines.append(
            "Число реальных bank paths и model replay B приведены отдельно. Сохранённый timer объединяет bank+model kernel time, поэтому раздельное время не фабрикуется."
        )
        lines.extend(
            table(
                (
                    "cohort",
                    "law",
                    "bank paths",
                    "model paths (B)",
                    "bank+model kernel seconds",
                    "audit+alternatives seconds",
                ),
                costs,
            )
        )
    else:
        lines.append("Артефакты cost-*.json отсутствуют.")

    lines.extend(["", *supplement_lines()])
    lines.extend(
        [
            "",
            "## Ограничения квалификации",
            "",
            "- Результаты относятся к заданному синтетическому протоколу и зафиксированному score, а не к полевой валидности.",
            "- Тяжёлые хвосты и GARCH — заранее заданная misspecification для Gaussian model replay; replay не является distribution-free p-value.",
            "- `driftfdr`: source unavailable; алгоритм и неподтверждённые числа не реконструируются и не сравниваются.",
            "- Архивная development-проверка не заменяет независимый holdout и не допускает чтения закрытых сигналов.",
            "",
            "## Команды и stdout",
            "",
            *command_lines(receipt, results),
            "",
        ]
    )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, default=ROOT / "results", help="completed or STOP result directory")
    parser.add_argument("--out", type=Path, default=ROOT / "report" / "REPORT.md", help="Markdown output path")
    args = parser.parse_args(argv)
    output = render(args.results)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(output, encoding="utf-8", newline="\n")
    print(f"Wrote deterministic E147 report: {args.out}")


if __name__ == "__main__":
    main()

"""Блочный монитор ошибок прогноза и таблица достижимости заявки."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter
from contextlib import nullcontext
from math import isqrt
from pathlib import Path

from fleetcal.block_flags import resolution
from fleetcal.detector_flags import DETECTOR_MODES, DetectorFlags
from fleetcal.quick import _number, read_csv


def _divisors(horizon):
    small = []
    large = []
    for divisor in range(1, isqrt(horizon) + 1):
        quotient, remainder = divmod(horizon, divisor)
        if remainder == 0:
            small.append(divisor)
            if quotient != divisor:
                large.append(quotient)
    return [*small, *reversed(large)]


def _table(horizon, models, periods, deadline, as_json):
    rows = [
        resolution(horizon=horizon, block=block, models=models, periods=periods, deadline=deadline)
        for block in _divisors(horizon)
    ]
    note = "Расчёт для первого периода без требования флага. Достижимость не доказывает мощность или обменность."
    plan = {"horizon": horizon, "models": models, "periods": periods, "deadline": deadline}
    if as_json:
        print(json.dumps({"plan": plan, "resolution": rows, "note": note}, ensure_ascii=False, allow_nan=False))
        return
    print(f"Моделей {models}, периодов {periods}, горизонт {horizon}, срок от начала периода {deadline}.")
    print("Блок   Окна   Первый такт   К сроку       Мин. p        Порог")
    for row in rows:
        tick = "—" if row["earliest_tick"] is None else str(row["earliest_tick"])
        reachable = "да" if row["reachable"] else "нет"
        print(
            f"{row['block']:4d} {row['windows']:6d} {tick:>13} {reachable:>9} "
            f"{row['p_floor']:12.6g} {row['level']:12.6g}"
        )
    print(note)


def _replay(path, horizon, block, periods, tolerance, save, as_json, confirm_every, detector):
    names, rows = read_csv(path, tolerance, (periods + 1) * horizon)
    history = dict(zip(names, map(list, zip(*rows[:horizon], strict=True)), strict=True))
    monitor = DetectorFlags(history, block=block, periods=periods, confirm_every=confirm_every, detector=detector)
    flags = Counter()
    flagged_ticks = 0
    checks = 0
    alerts = 0
    first_decision = None
    output = save.open("x", encoding="utf-8", newline="\n") if save is not None else nullcontext()
    with output as out:
        for index, bits in enumerate(rows[horizon:]):
            period, tick = divmod(index, horizon)
            records = monitor.update(bits, period=period + 1, tick=tick + 1)
            flagged_ticks += any(record["flags"] for record in records)
            for record in records:
                flags.update(record["flags"])
                checks += record["trigger"] == "confirmation"
                if record["alert"]:
                    alerts += 1
                    if first_decision is None:
                        first_decision = record
                if out is not None:
                    out.write(json.dumps(record, ensure_ascii=False, allow_nan=False) + "\n")
    note = "Гарантия требует обменности сумм ошибок в блоках опоры и штатного периода."
    if not monitor.complete:
        raise RuntimeError("план не завершён")
    if as_json:
        print(
            json.dumps(
                {
                    "models": len(names),
                    "horizon": horizon,
                    "periods": periods,
                    "block": block,
                    "tolerance": str(tolerance) if tolerance is not None else None,
                    "test_observations": len(names) * horizon * periods,
                    "flags": dict(flags),
                    "raw_flags": flags.total(),
                    "flagged_ticks": flagged_ticks,
                    "detector": detector,
                    "confirm_every": confirm_every,
                    "confirmation_checks": checks,
                    "reviews": alerts,
                    "first_decision": first_decision,
                    "note": note,
                },
                ensure_ascii=False,
                allow_nan=False,
            )
        )
        return
    print(f"Сырых флагов {flags.total()}, первых заявок {alerts}.")
    if first_decision is None:
        print("Первой заявки нет.")
    else:
        r = first_decision
        print(f"Первая заявка — {r['address']}, период {r['period']}, такт {r['tick']}.")
        print(
            f"Последний флаг {'+'.join(r['last_detectors'])} на такте {r['last_flag_tick']}, "
            f"p = {r['p_value']:.7g}, порог = {r['level']:.7g}."
        )
    print(note)


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    cli.add_argument("csv", type=Path, nargs="?", help="UTF-8 CSV с непрерывной нумерацией tick от 1")
    cli.add_argument("--horizon", type=int, default=720, help="тактов в периоде, по умолчанию 720")
    cli.add_argument("--block", type=int, help="тактов в блоке для CSV, по умолчанию 1")
    cli.add_argument("--periods", type=int, default=1, help="число проверяемых периодов, по умолчанию 1")
    cli.add_argument("--tolerance", help="порог абсолютной ошибки для пар прогноз и факт")
    cli.add_argument("--save", type=Path, help="новый JSONL с флагами и проверками")
    cli.add_argument(
        "--confirm-every", type=int, help="после флага разрешить проверку на кратных этому шагу тактах до конца периода"
    )
    cli.add_argument("--detector", choices=DETECTOR_MODES, help="источник флагов для всего парка, по умолчанию or")
    cli.add_argument("--json", action="store_true", help="вывод в JSON")
    cli.add_argument("--models", type=int, help="число моделей для таблицы, по умолчанию 100")
    cli.add_argument("--deadline", type=int, help="срок в тактах для таблицы, по умолчанию 192")
    args = cli.parse_args(argv)
    try:
        if min(args.horizon, args.periods) < 1:
            raise ValueError("горизонт и число периодов должны быть положительными")
        if args.csv is None:
            if any(
                value is not None
                for value in (args.save, args.tolerance, args.block, args.confirm_every, args.detector)
            ):
                raise ValueError("--save, --tolerance, --block, --confirm-every и --detector применяются с CSV")
            models = 100 if args.models is None else args.models
            deadline = min(192, args.horizon) if args.deadline is None else args.deadline
            if min(models, deadline) < 1:
                raise ValueError("число моделей и срок должны быть положительными")
            _table(args.horizon, models, args.periods, deadline, args.json)
        else:
            if args.models is not None or args.deadline is not None:
                raise ValueError("--models и --deadline применяются только без CSV")
            block = 1 if args.block is None else args.block
            if block < 1 or args.horizon % block:
                raise ValueError("длина блока должна быть положительным делителем горизонта")
            tolerance = None if args.tolerance is None else _number(args.tolerance)
            if tolerance is not None and tolerance < 0:
                raise ValueError("допуск должен быть неотрицательным")
            _replay(
                args.csv,
                args.horizon,
                block,
                args.periods,
                tolerance,
                args.save,
                args.json,
                args.confirm_every,
                args.detector or "or",
            )
    except (csv.Error, OSError, ValueError) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

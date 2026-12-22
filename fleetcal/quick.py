"""Запуск на двух открытых архивах или одном CSV с прогнозами либо ошибками."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter
from datetime import datetime
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from pathlib import Path

from fleetcal.demo import CASES, SITES, panels
from fleetcal.flag_rank import FlagRank
from fleetcal.live import DETECTOR_NAMES, LiveFleet
from fleetcal.native import flag_score


def _number(value):
    try:
        x = Decimal(value)
    except InvalidOperation:
        raise ValueError(f"не число {value!r}") from None
    if x.is_zero():
        return Fraction(0)
    if not x.is_finite() or abs(x.adjusted()) > 1000:
        raise ValueError("ожидалось конечное число в допустимом диапазоне")
    return Fraction(x)


def read_csv(path, tolerance, total):
    """Validate a whole replay, including the reference, before producing any output."""
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        header = next(reader, [])
        if len(header) < 2 or header[0] != "tick" or len(set(header)) != len(header):
            raise ValueError("нужен заголовок tick и уникальные столбцы моделей")
        paired = tolerance is not None
        if paired:
            names = [name.removesuffix(".prediction") for name in header[1::2]]
            if header[1:] != [f"{a}.{s}" for a in names for s in ("prediction", "actual")]:
                raise ValueError("при --tolerance нужны пары model.prediction,model.actual")
        else:
            names = header[1:]
        if any(not a or not a.isprintable() or a != a.strip() for a in names):
            raise ValueError("пустое или некорректное имя модели")
        rows = []
        for tick, row in enumerate(reader, 1):
            if tick > total or len(row) != len(header) or row[0] != str(tick):
                raise ValueError(f"нарушены порядок, длина плана или состав моделей на такте {tick}")
            if paired:
                values = [_number(v) for v in row[1:]]
                bits = tuple(int(abs(p - y) > tolerance) for p, y in zip(values[::2], values[1::2], strict=True))
            else:
                if any(v not in ("0", "1") for v in row[1:]):
                    raise ValueError(f"на такте {tick} ожидаются только 0 и 1 без пропусков")
                bits = tuple(map(int, row[1:]))
            rows.append(bits)
    if len(rows) != total:
        raise ValueError(f"нужны {total} тактов вместе с опорой, получено {len(rows)}")
    return names, rows


def example(site, case):
    panel = panels()[site]
    addresses = panel["addresses"]
    blocks = [[panel["references"][a] for a in addresses], *panel["cases"][case]]
    rows = [tuple(map(int, bits)) for block in blocks for bits in zip(*block, strict=True)]
    return addresses, rows, panel["clocks"]


def _risk_rows(monitor, period, tick, bits, prefixes):
    out = []
    for address, bit, prefix in zip(monitor.addresses, bits, prefixes, strict=True):
        prefix.append(bit)
        r = monitor.update(address, bit, period=period, tick=tick)
        if not r.flags:
            continue
        if r.alert:
            reason = "review"
        elif r.first_alert is not None:
            reason = "model_slot_used"
        else:
            reason = "above_level"
        out.append(
            {
                "address": address,
                "period": period,
                "tick": tick,
                "flags": list(r.flags),
                "score": flag_score(prefix),
                "p_value": r.p_value,
                "level": r.level,
                "bonferroni_p": r.fleet_p_value,
                "start": r.start,
                "reference_rate": r.reference_mean,
                "window_rate": r.window_mean,
                "alert": r.alert,
                "reason": reason,
            }
        )
    return out


def evaluate(names, rows, *, site, case, horizon, periods, history, method, formal=False, clocks=None):
    """Feed all ticks. The bank and plan are never inferred from future flag counts."""
    n = history * horizon
    if len(rows) != n + horizon * periods:
        raise ValueError("план не совпадает с длиной наблюдений")
    if len(set(names)) != len(names):
        raise ValueError("имена моделей должны быть уникальными")
    refs = dict(zip(names, zip(*rows[:n], strict=True), strict=True))
    if method == "risk":
        if history != 1 or formal:
            raise ValueError("для risk нужна одна опора без --assume-exchangeable")
        monitor = LiveFleet(refs, periods=periods, horizon=horizon, stride=24, mode="flags", followup=0)
        basis = "conditional_loss_growth"
    elif method == "rank":
        monitor = FlagRank(refs, periods=periods, horizon=horizon, assume_exchangeable=formal)
        basis = "exchangeable_healthy_maxima" if formal else "empirical_only"
    else:
        raise ValueError("ожидался risk или rank")
    rows_out = []
    limits = []
    for period in range(1, periods + 1):
        if method == "rank":
            limits.append(monitor.required_history)
        prefixes = [[] for _ in names]
        for tick in range(1, horizon + 1):
            index = n + (period - 1) * horizon + tick
            bits = rows[index - 1]
            if method == "rank":
                flags = monitor.update(bits, period=period, tick=tick)
            else:
                flags = _risk_rows(monitor, period, tick, bits, prefixes)
            for record in flags:
                record["flag_score"] = record.pop("score")
                record["p_value_basis"] = (
                    "conditional_loss_growth" if method == "risk" else ("fleet_flag_maximum" if formal else None)
                )
                record.update(site=site, case=case, basis=basis, input_tick=index)
                if clocks is not None:
                    record["nominal_close_utc"] = clocks[period - 1][tick - 1]
                rows_out.append(record)
    if not monitor.complete:
        raise RuntimeError("план не завершён")
    counts = Counter(d for r in rows_out for d in r["flags"])
    raw = len({(r["period"], r["address"]) for r in rows_out})
    alerts = [r for r in rows_out if r["alert"]]
    result = {
        "site": site,
        "case": case,
        "method": method,
        "basis": basis,
        "addresses": list(names),
        "periods": periods,
        "horizon": horizon,
        "reference_periods": history,
        "test_observations": len(names) * horizon * periods,
        "flags": {d: counts[d] for d in DETECTOR_NAMES},
        "flagged_ticks": len(rows_out),
        "raw_reviews": raw,
        "reviews": len(alerts),
        "first_alerts": alerts,
        "false_reviews": None,
    }
    if method == "rank":
        result["min_history_by_period"] = limits
        result["resolution_sufficient"] = [history >= minimum for minimum in limits]
    return result, rows_out


def _timing(site, case, records, clocks):
    """Report the frozen E210 paired endpoint using nominal calendar closes."""
    names, rows, _ = example(site, "original")
    _, baseline = evaluate(
        names, rows, site=site, case="original", horizon=720, periods=2, history=1, method="risk", clocks=clocks
    )
    starts = [datetime.fromisoformat(p["onset"]) for p in panels()[site]["source"]["periods"]]
    deadline = 192 if case == "strong" else 576

    def timely(source, reviews):
        first = {}
        for r in source:
            if reviews and not r["alert"]:
                continue
            close = datetime.fromisoformat(r["nominal_close_utc"])
            delay = (close - starts[r["period"] - 1]).total_seconds() / 3600
            first.setdefault((r["address"], r["period"]), delay)
        return {key for key, delay in first.items() if 0 < delay <= deadline}

    changed = timely(records, True)
    original = timely(baseline, True)
    return {
        "deadline_hours": deadline,
        "paths": len(names) * len(clocks),
        "raw_timely": len(timely(records, False)),
        "timely": len(changed),
        "baseline_timely": len(original),
        "new_timely": len(changed - original),
        "lost_timely": len(original - changed),
    }


def _show(summaries):
    print("Поток                 Моделей  Фактов   ADWIN   DDM    PH   До   После")
    for s in summaries:
        f = s["flags"]
        print(
            f"{s['site'][:20]:20} {len(s['addresses']):8} {s['test_observations']:7} "
            f"{f['adwin']:7} {f['ddm']:5} {f['ph']:5} {s['raw_reviews']:4} {s['reviews']:7}"
        )
    print("До и после — число первых заявок на разбор. Факты опоры исключены.")
    first = summaries[0]
    if first["case"] != "input":
        print(
            "Архив E210, режим flags+0. "
            + {
                "original": "Исходные ошибки без внесённого ухудшения.",
                "moderate": "Искусственное умеренное ухудшение.",
                "strong": "Искусственное сильное ухудшение.",
            }[first["case"]]
        )
    if "intervention" in first:
        for s in summaries:
            v = s["intervention"]
            print(
                f"{s['site']} за {v['deadline_hours']} ч от вмешательства — "
                f"{v['timely']}/{v['paths']} в срок, из них {v['new_timely']} новых относительно исходной истории."
            )
    if first["method"] == "risk":
        print("p проверяет рост риска ошибки. До одной заявки на модель за период.")
    else:
        print("Ранг балла на флаге. До одной заявки на парк за период.")
        if first["basis"] == "empirical_only":
            print("Только эмпирические ранги. Заявки отключены, p не присваивается.")
        if not all(first["resolution_sufficient"]):
            print("Не хватает истории. Минимум по периодам:", first["min_history_by_period"])
    print("Заявка требует проверки человеком. Число ложных тревог по этим данным неизвестно.")
    for s in summaries:
        for r in s["first_alerts"]:
            print(
                f"  {r['address']}   период {r['period']}   такт {r['tick']}   "
                f"{'+'.join(r['flags'])}   p={r['p_value']:.5g}   порог={r['level']:.5g}"
            )


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    cli.add_argument("csv", type=Path, nargs="?", help="UTF-8 CSV с непрерывной нумерацией tick от 1")
    cli.add_argument("--horizon", type=int, help="число наблюдений в периоде, обычно 720")
    cli.add_argument("--periods", type=int, help="число проверяемых периодов, по умолчанию 1 для CSV")
    cli.add_argument("--history", type=int, help="число первых полных периодов опоры, по умолчанию 1")
    cli.add_argument("--tolerance", help="порог абсолютной ошибки для пар прогноз и факт")
    cli.add_argument("--method", choices=("risk", "rank"), default="risk", help="рост риска или ранг флага")
    cli.add_argument("--assume-exchangeable", action="store_true", help="вы заявляете обменность здоровых максимумов")
    cli.add_argument("--case", choices=CASES, help="сценарий архива E210, по умолчанию original")
    cli.add_argument("--site", choices=SITES, help="выбор одного архива")
    cli.add_argument("--save", type=Path, help="новый JSONL с каждым тактом, где были флаги")
    cli.add_argument("--json", action="store_true", help="сводка в JSON")
    args = cli.parse_args(argv)
    try:
        if args.csv is not None:
            if args.site or args.case:
                raise ValueError("--site и --case применяются только к встроенным архивам")
            h = 720 if args.horizon is None else args.horizon
            t = 1 if args.periods is None else args.periods
            b = 1 if args.history is None else args.history
            if min(h, t, b) < 1:
                raise ValueError("длины должны быть положительными")
            tol = None if args.tolerance is None else _number(args.tolerance)
            if tol is not None and tol < 0:
                raise ValueError("допуск должен быть неотрицательным")
            names, rows = read_csv(args.csv, tol, (b + t) * h)
            summary, log = evaluate(
                names,
                rows,
                site=args.csv.name,
                case="input",
                horizon=h,
                periods=t,
                history=b,
                method=args.method,
                formal=args.assume_exchangeable,
            )
            summary["tolerance"] = args.tolerance
            summaries = [summary]
        else:
            if (
                any(v is not None for v in (args.horizon, args.periods, args.history, args.tolerance))
                or args.assume_exchangeable
                or args.method != "risk"
            ):
                raise ValueError("встроенные примеры используют фиксированный план E210, для настройки передайте CSV")
            summaries, log = [], []
            for site in [args.site] if args.site else SITES:
                case = args.case or "original"
                names, rows, clocks = example(site, case)
                summary, records = evaluate(
                    names, rows, site=site, case=case, horizon=720, periods=2, history=1, method="risk", clocks=clocks
                )
                if case != "original":
                    summary["intervention"] = _timing(site, case, records, clocks)
                summaries.append(summary)
                log.extend(records)
        if args.save:
            with args.save.open("x", encoding="utf-8", newline="\n") as out:
                for record in log:
                    out.write(json.dumps(record, ensure_ascii=False, allow_nan=False) + "\n")
        if args.json:
            print(json.dumps({"streams": summaries}, allow_nan=False))
        else:
            _show(summaries)
            if args.save:
                print(f"Журнал сохранён в {args.save}")
    except (csv.Error, ValueError, OSError) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

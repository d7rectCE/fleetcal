"""Read a fleet comparison plan and emit one ForecastGapMonitor reading per JSONL row."""

from __future__ import annotations

import argparse
import json
import sys
from contextlib import nullcontext
from dataclasses import fields
from decimal import MAX_EMAX, MIN_EMIN, ROUND_CEILING, ROUND_HALF_EVEN, Context, Decimal
from fractions import Fraction
from pathlib import Path

if __package__:
    from .forecast_gap import ForecastGapMonitor, GapReading, _decimal_token
else:  # The two files also run together without loading fleetcal.__init__.
    from forecast_gap import ForecastGapMonitor, GapReading, _decimal_token

_MAX_CHARS = 1_048_576


def _integer(token: str) -> int:
    if len(token.lstrip("-")) > 36:
        raise ValueError("JSON integer exceeds 36 digits")
    return int(token)


def _unique(items):
    result = {}
    for k, v in items:
        if k in result:
            raise ValueError(f"duplicate JSON key {k!r}")
        result[k] = v
    return result


def _object(text: str):
    if len(text) > _MAX_CHARS:
        raise ValueError("JSON object exceeds 1 Mi characters")
    obj = json.loads(
        text, parse_int=_integer, parse_float=_decimal_token, parse_constant=_decimal_token, object_pairs_hook=_unique
    )
    if not isinstance(obj, dict):
        raise ValueError("expected a JSON object")  # noqa: TRY004 - invalid JSON document
    return obj


def _compact(value: Fraction, rounding: str) -> str:
    ctx = Context(prec=18, rounding=rounding, Emin=MIN_EMIN, Emax=MAX_EMAX, traps=[])
    return str(ctx.divide(Decimal(value.numerator), Decimal(value.denominator)))


def as_json(reading: GapReading) -> str:
    """Round probabilities up. The exact quota and per-tick ratios stay rational."""
    out = {}
    for f in fields(reading):
        value = getattr(reading, f.name)
        if f.name in ("p_now", "p_adjusted"):
            value = _compact(value, ROUND_CEILING)
        elif f.name in ("mean_normalized", "mean_difference"):
            value = _compact(value, ROUND_HALF_EVEN)
        elif isinstance(value, Fraction):
            value = str(value)
        out[f.name] = value
    return json.dumps(out, ensure_ascii=False, allow_nan=False, separators=(",", ":"))


def annotate(plan, source, sink):
    monitor = ForecastGapMonitor(**plan)
    line = 0
    while text := source.readline(_MAX_CHARS + 1):
        line += 1
        if line == 1:
            text = text.removeprefix("\ufeff")
        try:
            event = _object(text)
            reading = monitor.update(**event)
        except (ValueError, TypeError, RecursionError) as exc:
            raise ValueError(f"line {line}: {exc}") from exc
        print(as_json(reading), file=sink, flush=True)
    monitor.close()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path, help="UTF-8 JSON object with addresses, mode, horizon and alpha")
    parser.add_argument("events", nargs="?", type=Path, default=Path("-"), help="UTF-8 JSONL file or - (stdin)")
    args = parser.parse_args(argv)
    try:
        with args.plan.open(encoding="utf-8-sig") as src:
            plan = _object(src.read(_MAX_CHARS + 1))
        stream = nullcontext(sys.stdin) if args.events == Path("-") else args.events.open(encoding="utf-8-sig")
        with stream as source:
            annotate(plan, source, sys.stdout)
    except (OSError, ValueError, TypeError, RecursionError) as exc:
        parser.exit(2, f"error: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

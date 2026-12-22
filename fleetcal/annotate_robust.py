"""Annotate JSONL facts with raw and robust Markov evidence, one line per tick."""

import argparse
import json
import sys
from contextlib import nullcontext
from dataclasses import fields
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from pathlib import Path
from typing import TextIO

from .annotate_markov import _decimal_text, _object
from .annotate_markov import as_json as _exact_json
from .robust_markov import RobustMarkovMonitor, RobustMarkovReading


def _short(value: Fraction, *, threshold: bool = False) -> str:
    """Round directly from the integer ratio without printing two huge integers."""
    n, d = value.as_integer_ratio()
    if not n or d.bit_length() < 1024:
        return _decimal_text(value, threshold=threshold)
    # log10(2) only estimates a starting scale. The inequalities establish
    # 10**11 <= scaled/d < 10**12 exactly. Since n/d <= 1, every downward
    # adjustment divides a strictly positive power of ten out of scaled.
    places = 11 + (d.bit_length() - n.bit_length()) * 30103 // 100000
    scaled = n * 10**places
    while scaled < d * 10**11:
        scaled *= 10
        places += 1
    while scaled >= d * 10**12:
        scaled //= 10
        places -= 1
    digits, remainder = divmod(scaled, d)
    if remainder and not threshold:
        digits += 1
    if digits == 10**12:
        digits //= 10
        places -= 1
    return str(Decimal(f"{digits}e-{places}"))


def as_json(reading: RobustMarkovReading, *, compact: bool = False) -> str:
    if not compact:
        return _exact_json(reading)
    row = {}
    for field in fields(reading):
        value = getattr(reading, field.name)
        if isinstance(value, Fraction):
            value = _short(value, threshold=field.name == "threshold")
        row[field.name] = value
    row["rounding"] = {"significant_digits": 12, "p": "up", "threshold": "down"}
    return json.dumps(row, ensure_ascii=False, allow_nan=False, separators=(",", ":"))


def annotate(plan: dict, source: TextIO, output: TextIO, *, compact: bool = False) -> None:
    try:
        monitor = RobustMarkovMonitor(**plan)
    except (ValueError, TypeError, InvalidOperation) as exc:
        raise ValueError(f"plan: {exc}") from exc
    for line_no, line in enumerate(source, 1):
        try:
            row = _object(line.removeprefix("\ufeff") if line_no == 1 else line)
            if set(row) - {"flags"} != {"address", "tick", "fact_id", "error"}:
                raise ValueError("expected address, tick, fact_id, error and optionally flags")
            reading = monitor.update(**row)
        except (ValueError, TypeError, InvalidOperation, RecursionError) as exc:
            raise ValueError(f"line {line_no}: {exc}") from exc
        print(as_json(reading, compact=compact), file=output, flush=True)
    monitor.close()


def main(argv: list[str] | None = None) -> int:
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    cli.add_argument("--compact", action="store_true", help="round p up and threshold down to 12 significant digits")
    cli.add_argument("plan", type=Path, metavar="PLAN.json")
    cli.add_argument("events", nargs="?", default="-", metavar="FACTS.jsonl", help="omit or use - for stdin")
    args = cli.parse_args(argv)
    try:
        plan = _object(args.plan.read_text(encoding="utf-8-sig"))
        with nullcontext(sys.stdin) if args.events == "-" else Path(args.events).open(encoding="utf-8-sig") as source:
            annotate(plan, source, sys.stdout, compact=args.compact)
    except (ValueError, TypeError, OSError, InvalidOperation, RecursionError) as exc:
        print(f"annotate_robust: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

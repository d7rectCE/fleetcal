"""Annotate a binary fact stream with exact, address-level Markov evidence."""

import argparse
import json
import sys
from contextlib import nullcontext
from dataclasses import fields
from decimal import MAX_EMAX, MIN_EMIN, ROUND_CEILING, ROUND_FLOOR, Context, Decimal, InvalidOperation
from fractions import Fraction
from pathlib import Path
from typing import TextIO

from .markov import MarkovMonitor, MarkovReading


def _unique(pairs):
    obj = {}
    for name, value in pairs:
        if name in obj:
            raise ValueError(f"duplicate JSON key {name!r}")
        obj[name] = value
    return obj


def _reject(token):
    raise ValueError(f"invalid JSON number {token}")


def _object(text):
    item = json.loads(text, parse_float=Decimal, object_pairs_hook=_unique, parse_constant=_reject)
    if not isinstance(item, dict):
        raise TypeError("expected a JSON object")
    return item


def _fraction_text(value: Fraction) -> str:
    # Decimal(int) is exact even beyond Python's decimal string digit
    # limit for int. Do not divide, change global limits or round p to zero.
    if value.denominator == 1:
        return str(value.numerator)
    return f"{Decimal(value.numerator):f}/{Decimal(value.denominator):f}"


def _decimal_text(value: Fraction, *, threshold: bool = False) -> str:
    """Round p up and the threshold down, independently of the caller's context."""
    ctx = Context(prec=12, rounding=ROUND_FLOOR if threshold else ROUND_CEILING, Emin=MIN_EMIN, Emax=MAX_EMAX)
    return str(ctx.divide(Decimal(value.numerator), Decimal(value.denominator)))


def as_json(reading: MarkovReading, *, compact: bool = False) -> str:
    row = {}
    for field in fields(reading):
        value = getattr(reading, field.name)
        if isinstance(value, Fraction):
            value = _decimal_text(value, threshold=field.name == "threshold") if compact else _fraction_text(value)
        row[field.name] = value
    if compact:
        row["rounding"] = {"significant_digits": 12, "p": "up", "threshold": "down"}
    return json.dumps(row, ensure_ascii=False, allow_nan=False, separators=(",", ":"))


def annotate(plan: dict, source: TextIO, output: TextIO, *, compact: bool = False) -> None:
    """Emit one JSON line per accepted input record and require complete delivery."""
    try:
        monitor = MarkovMonitor(**plan)
    except (TypeError, ValueError) as exc:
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
    cli.add_argument(
        "--compact", action="store_true", help="print p rounded up and threshold down to 12 significant digits"
    )
    cli.add_argument("plan", type=Path, metavar="PLAN.json")
    cli.add_argument("events", nargs="?", default="-", metavar="FACTS.jsonl", help="omit or use - for stdin")
    args = cli.parse_args(argv)
    try:
        plan = _object(args.plan.read_text(encoding="utf-8-sig"))
        with nullcontext(sys.stdin) if args.events == "-" else Path(args.events).open(encoding="utf-8-sig") as source:
            annotate(plan, source, sys.stdout, compact=args.compact)
    except (ValueError, TypeError, OSError, InvalidOperation, RecursionError) as exc:
        print(f"annotate_markov: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

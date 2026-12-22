"""Annotate a JSONL stream using two-sided adaptive Markov evidence."""

import argparse
import sys
from contextlib import nullcontext
from decimal import InvalidOperation
from pathlib import Path
from typing import TextIO

from .adaptive_markov import AdaptiveMarkovMonitor
from .annotate_markov import _object, as_json


def annotate(plan: dict, source: TextIO, output: TextIO, *, compact: bool = False) -> None:
    try:
        monitor = AdaptiveMarkovMonitor(**plan)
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
    cli.add_argument("--compact", action="store_true", help="round p up and threshold down to 12 significant digits")
    cli.add_argument("plan", type=Path, metavar="PLAN.json")
    cli.add_argument("events", nargs="?", default="-", metavar="FACTS.jsonl", help="omit or use - for stdin")
    args = cli.parse_args(argv)
    try:
        plan = _object(args.plan.read_text(encoding="utf-8-sig"))
        with nullcontext(sys.stdin) if args.events == "-" else Path(args.events).open(encoding="utf-8-sig") as source:
            annotate(plan, source, sys.stdout, compact=args.compact)
    except (ValueError, TypeError, OSError, ArithmeticError, RecursionError) as exc:
        print(f"annotate_adaptive: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Annotate one ordered period of external flags with MAE evidence in JSONL."""

import argparse
import json
import sys
from contextlib import nullcontext
from decimal import Decimal
from pathlib import Path

from fleetcal.mae_tolerance import MAETolerance


def _unique(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError(f"duplicate JSON key {key}")
        result[key] = value
    return result


def _read(line):
    data = json.loads(line, parse_float=Decimal, object_pairs_hook=_unique)
    if not isinstance(data, dict):
        raise TypeError("expected a JSON object")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("events", nargs="?", type=Path)
    args = parser.parse_args()
    pos = 0
    try:
        monitor = MAETolerance(**_read(args.plan.read_text("utf-8-sig")))
        stream = args.events.open(encoding="utf-8-sig") if args.events else nullcontext(sys.stdin)
        with stream as lines:
            for pos, line in enumerate(lines, 1):
                row = _read(line)
                if (
                    set(row) != {"position", "loss", "flag"}
                    or type(row["position"]) is not int
                    or row["position"] != pos
                ):
                    raise ValueError("expected consecutive position, loss and flag")
                reply = monitor.update(row["loss"], flag=row["flag"])
                print(json.dumps(reply, allow_nan=False), flush=True)
        if pos != monitor.h:
            raise ValueError("incomplete period")
    except (OSError, ValueError, TypeError) as exc:
        print(json.dumps({"line": pos, "error": str(exc)}), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())

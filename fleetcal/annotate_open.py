"""Accept one T5 plan and one ordered JSONL stream. Output includes pending and expired flags."""

import argparse
import json
import sys
from contextlib import nullcontext
from pathlib import Path

from fleetcal.annotate_mae import _read
from fleetcal.open_mae import OpenFleet, OpenMAE


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("events", nargs="?", type=Path)
    args = parser.parse_args()
    pos = 0
    try:
        plan = _read(args.plan.read_text("utf-8-sig"))
        group = "scales" in plan
        monitor = (OpenFleet if group else OpenMAE)(**plan)
        keys = {"losses", "flags"} if group else {"loss", "flag"}
        with args.events.open(encoding="utf-8-sig") if args.events else nullcontext(sys.stdin) as stream:
            for pos, line in enumerate(stream, 1):
                row = _read(line)
                i = row.pop("position", None)
                if type(i) is not int or i != pos or set(row) != keys:
                    raise ValueError("invalid fields or position")
                result = monitor.update(**row)
                print(json.dumps(result, allow_nan=False), flush=True)
        if pos != monitor.h:
            raise ValueError("incomplete period")
    except (OSError, ValueError, TypeError) as exc:
        print(json.dumps({"line": pos, "error": str(exc)}), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())

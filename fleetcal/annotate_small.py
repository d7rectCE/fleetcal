"""One-pass JSONL interface for the twenty-member E260 groups."""

import argparse
import json
import sys
from contextlib import nullcontext
from dataclasses import asdict
from pathlib import Path

from .annotate_markov import _object, _reject, _unique
from .small_deadline import SmallDeadlineMonitor


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("calibration", type=Path)
    parser.add_argument("facts", type=Path, nargs="?")
    args = parser.parse_args(argv)
    line = 0
    try:
        plan = _object(args.plan.read_text(encoding="utf-8-sig"))
        if (
            set(plan) != {"groups", "histories"}
            or not isinstance(plan["histories"], dict)
            or not isinstance(plan["groups"], list)
            or not all(isinstance(group, list) for group in plan["groups"])
            or not all(isinstance(history, list) for history in plan["histories"].values())
        ):
            raise ValueError("expected groups of addresses and a history array per address")
        cal = json.loads(
            args.calibration.read_text(encoding="utf-8-sig"), object_pairs_hook=_unique, parse_constant=_reject
        )
        monitor = SmallDeadlineMonitor(plan["histories"], plan["groups"], cal)
        with args.facts.open(encoding="utf-8-sig") if args.facts else nullcontext(sys.stdin) as src:
            for line, text in enumerate(src, 1):
                fact = _object(text)
                if set(fact) != {"address", "tick", "error"}:
                    raise ValueError("expected address, tick, error")
                result = monitor.update(**fact)
                print(json.dumps(asdict(result), allow_nan=False, separators=(",", ":")), flush=True)
    except (OSError, ValueError, TypeError, OverflowError, RecursionError) as err:
        print(json.dumps({"line": line, "error": str(err)}), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

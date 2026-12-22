"""JSONL for the E277 conditional rank. The E276 interface keeps its old output."""

import argparse
import json
import sys
from contextlib import nullcontext

from fleetcal.annotate_score import DETECTORS
from fleetcal.river_flag import FleetCal


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("file", nargs="?", default="-")
    p.add_argument("--detector", choices=DETECTORS, default="ph")
    p.add_argument("--horizon", type=int, default=720)
    p.add_argument("--seed", type=int)
    p.add_argument("--flag-seed", type=int)
    p.add_argument("--flag-attempts", type=int, default=65536)
    args = p.parse_args(argv)
    line = 0
    try:
        monitor = FleetCal(
            DETECTORS[args.detector](),
            horizon=args.horizon,
            seed=args.seed,
            flag_seed=args.flag_seed,
            flag_attempts=args.flag_attempts,
            flag_calibration=True,
        )
        with nullcontext(sys.stdin) if args.file == "-" else open(args.file, encoding="utf-8-sig") as src:
            for line, raw in enumerate(src, 1):
                obj = json.loads(raw)
                if type(obj) is not dict or set(obj) != {"x"} or type(obj["x"]) not in (int, float):
                    raise ValueError('expected {"x": number}')
                print(json.dumps(monitor.update(obj["x"]), allow_nan=False), flush=True)
    except (ValueError, RuntimeError, OverflowError, OSError) as exc:
        print(json.dumps({"line": line, "error": str(exc)}), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

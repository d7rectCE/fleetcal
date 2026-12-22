"""One JSONL stream per fresh River detector and planned period."""

import argparse
import json
import sys
from contextlib import nullcontext

from river import drift

from fleetcal.river_score import FleetCal

DETECTORS = {"ph": drift.PageHinkley, "ddm": drift.binary.DDM, "adwin": drift.ADWIN}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", nargs="?", default="-", help='JSONL, one {"x": number} per line, default stdin')
    parser.add_argument("--detector", choices=DETECTORS, default="ph")
    parser.add_argument("--horizon", type=int, default=720)
    parser.add_argument("--seed", type=int, help="fixed seed for reproducible replay only")
    parser.add_argument("--max-draws", type=int)
    args = parser.parse_args(argv)
    line = 0
    try:
        monitor = FleetCal(DETECTORS[args.detector](), horizon=args.horizon, seed=args.seed, max_draws=args.max_draws)
        with nullcontext(sys.stdin) if args.file == "-" else open(args.file, encoding="utf-8-sig") as source:
            for line, raw in enumerate(source, 1):
                obj = json.loads(raw)
                if type(obj) is not dict or set(obj) != {"x"} or type(obj["x"]) not in (int, float):
                    raise ValueError('expected {"x": number}')
                print(json.dumps(monitor.update(obj["x"]), allow_nan=False), flush=True)
    except (OSError, ValueError, RuntimeError, OverflowError) as exc:
        print(json.dumps({"line": line, "error": str(exc)}), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

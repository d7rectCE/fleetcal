"""Single-period external flag verification. Accept only the configured events."""

import argparse
import json
import sys
from fractions import Fraction
from pathlib import Path

from fleetcal.native import flag_score
from fleetcal.verify_flags import FlagCalibration


def _unique(items):
    result = {}
    for k, v in items:
        if k in result:
            raise ValueError(f"duplicate key: {k}")
        result[k] = v
    return result


def _names(values):
    if (
        type(values) is not list
        or not values
        or any(type(v) is not str or not v.strip() for v in values)
        or len(values) != len(set(values))
    ):
        raise ValueError("use a nonempty list of unique names")
    return set(values)


def annotate(plan, lines):
    required = {"addresses", "detectors", "horizon", "maxima", "input", "basis", "budget"}
    if not isinstance(plan, dict) or not required <= plan.keys() <= required | {"failure"}:
        raise ValueError("invalid flag plan")
    if plan["input"] not in ("bits", "scores"):
        raise ValueError("input must be bits or scores")
    binary = plan["input"] == "bits"
    names = _names(plan["addresses"])
    detectors = _names(plan["detectors"])
    if type(plan["budget"]) is not str or ("failure" in plan and type(plan["failure"]) is not str):
        raise ValueError("use strings for exact risk levels")
    cal = FlagCalibration(
        plan["maxima"],
        horizon=plan["horizon"],
        addresses=len(names),
        budget=Fraction(plan["budget"]),
        basis=plan["basis"],
        failure=Fraction(plan["failure"]) if "failure" in plan else None,
    )
    states = {key: cal.start() for key in names}
    histories = {key: [] for key in names}
    expected = {"address", "tick", "flags", "bit" if binary else "score"}
    for line in lines:
        obj = json.loads(line, object_pairs_hook=_unique)
        if not isinstance(obj, dict) or obj.keys() != expected:
            raise ValueError("unexpected event fields")
        key = obj["address"]
        if not isinstance(key, str) or key not in names:
            raise ValueError("unknown address")
        flags = obj["flags"]
        if not (binary and flags == []) and not _names(flags) <= detectors:
            raise ValueError("unplanned detector")
        t = obj["tick"]
        if binary:
            word = histories[key]
            if type(obj["bit"]) is not int or obj["bit"] not in (0, 1) or t != len(word) + 1:
                raise ValueError("provide consecutive binary observations from tick 1")
            word.append(obj["bit"])
            score = flag_score(word) if flags else None
        else:
            score = obj["score"]
        result = states[key].update(t, flags, score)
        if result is not None:
            yield {"address": key, **result}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("events", nargs="?", type=argparse.FileType("r", encoding="utf-8-sig"), default=sys.stdin)
    args = parser.parse_args()
    try:
        plan = json.loads(args.plan.read_text("utf-8-sig"), object_pairs_hook=_unique)
        for obj in annotate(plan, args.events):
            print(json.dumps(obj, ensure_ascii=False, allow_nan=False), flush=True)
    except (ValueError, TypeError, ArithmeticError, OSError) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

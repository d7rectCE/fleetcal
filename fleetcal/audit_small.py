"""One-way lag-six warning on an E260 plan. No calibration or model changes."""

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np

from .annotate_markov import _object
from .group_audit import _extra
from .markov import _bit, _labels


def check_plan(plan, periods=1):
    """Check all rows before monitoring. A clear screen never certifies E260."""
    if type(periods) is not int or periods < 1:
        raise ValueError("periods must be a positive integer fixed before screening")
    if not isinstance(plan, dict) or set(plan) != {"groups", "histories"}:
        raise ValueError("expected groups and histories")
    groups, rows = plan["groups"], plan["histories"]
    if not isinstance(rows, dict) or len(rows) != 100 or not isinstance(groups, list) or len(groups) != 5:
        raise ValueError("need five groups and 100 histories")
    if not all(isinstance(g, list) and len(g) == 20 for g in groups):
        raise ValueError("expected 20 addresses per group")
    order = _labels(tuple(k for g in groups for k in g), "address")
    if set(order) != set(rows):
        raise ValueError("group addresses must match histories")
    cutoff = math.log(2000) + math.log(periods)
    scores = {}
    for name in order:
        row = rows[name]
        if not isinstance(row, list) or len(row) != 720:
            raise ValueError("expected 720 history bits per address")
        x = np.array([_bit(v) for v in row], dtype=np.int8)
        code = 4 * x[:-6] + 2 * x[5:-1] + x[6:]
        scores[name] = float(_extra(np.bincount(code, minlength=8).reshape(2, 2, 2)))
    warnings = [k for k in order if scores[k] > cutoff + 1e-8]
    return {
        "status": "reject" if warnings else "no_violation_detected",
        "automatic_release": False,
        "test": "lag6_available_facts",
        "periods": periods,
        "cutoff": cutoff,
        "warnings": warnings,
        "log_e": scores,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--periods", type=int, default=1)
    args = parser.parse_args(argv)
    try:
        result = check_plan(_object(args.plan.read_text(encoding="utf-8-sig")), args.periods)
        print(json.dumps(result, allow_nan=False))
        return 3 if result["warnings"] else 0
    except (OSError, ValueError, TypeError, OverflowError) as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())

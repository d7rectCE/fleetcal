"""Prepare one E260 shadow replay from an aligned ten-minute panel."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np

from .annotate_markov import _object
from .audit_small import check_plan
from .error_transform import ErrorTransform, background
from .markov import _labels


def prepare(panel, seed, periods=1):
    """Fit on an earlier segment. Emit a plan, then calendar-ordered shadow facts."""
    if type(seed) is not int or seed < 0:
        raise ValueError("use a nonnegative integer seed fixed before evaluation")
    if not isinstance(panel, dict) or set(panel) != {"target", "external", "groups", "train_end", "control_start"}:
        raise ValueError("expected target, external, groups, train_end and control_start")
    target, external = panel["target"], panel["external"]
    if not isinstance(target, dict) or not isinstance(external, dict) or len(target) != 100 or len(external) != 34:
        raise ValueError("need 100 targets and 34 external addresses")
    _labels(tuple(target) + tuple(external), "address")
    train, cut = panel["train_end"], panel["control_start"]
    if type(train) is not int or type(cut) is not int or train < 6 or cut - train < 720:
        raise ValueError("separate training, 720 pre-control facts and control")
    size = len(next(iter(target.values())))
    if size <= cut:
        raise ValueError("no control window")
    for row in [*target.values(), *external.values()]:
        if not isinstance(row, list) or len(row) != size or any(type(v) is not int or v not in (-1, 0, 1) for v in row):
            raise ValueError("expected aligned integer arrays of -1/0/1")
    ext = background(list(external.values()))
    histories = {}
    facts = []
    counts = {}
    for i, k in enumerate(sorted(target)):
        x = np.array(target[k], dtype=np.int8)
        earlier = np.flatnonzero(x[train:cut] >= 0)
        if len(earlier) < 720:
            raise ValueError(f"{k}: insufficient post-training reference")
        start = train + int(earlier[-720])
        model = ErrorTransform.fit(x[:train], ext[:train], "full")
        rng = np.random.default_rng([seed, i])
        z = model.transform(
            x[start:], ext[start:], rng.random(size - start), offset=start, history=x[start - 6 : start]
        )
        ref = z[: cut - start]
        histories[k] = ref[ref >= 0].tolist()
        ticks = np.flatnonzero(z[cut - start :] >= 0)[:720]
        counts[k] = len(ticks)
        for t, j in enumerate(ticks, 1):
            facts.append((int(j) + cut, {"address": k, "tick": t, "error": int(z[cut - start + j])}))
    plan = {"groups": panel["groups"], "histories": histories}
    screen = check_plan(plan, periods=periods)
    facts.sort(key=lambda r: r[0])
    return {
        "shadow_only": True,
        "seed": seed,
        "mode": "full",
        "plan": plan,
        "screen": screen,
        "counts": counts,
        "grid_indices": [i for i, _ in facts],
        "facts": [r for _, r in facts],
    }


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("panel", type=Path)
    cli.add_argument("--seed", type=int, required=True)
    cli.add_argument("--periods", type=int, default=1)
    args = cli.parse_args(argv)
    try:
        result = prepare(_object(args.panel.read_text(encoding="utf-8-sig")), args.seed, args.periods)
        print(json.dumps(result, allow_nan=False, separators=(",", ":")))
        return 3 if result["screen"]["warnings"] else 0
    except (ValueError, TypeError, OSError, OverflowError) as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())

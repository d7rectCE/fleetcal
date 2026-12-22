"""Select calendar contexts from 60 complete daily score grids. JSON to JSON."""

import argparse
import json
import sys
from pathlib import Path

from .annotate_markov import _reject, _unique
from .hour_match import MODES, choose


def select_hours(payload):
    """Daily Brier scores for each hour, or null for a low-coverage cell."""
    if not isinstance(payload, dict) or set(payload) != {"scores"} or not isinstance(payload["scores"], dict):
        raise ValueError("expected a scores object")
    data = payload["scores"]
    labels = MODES if set(data) == set(MODES) else MODES[:4]
    if set(data) != set(labels):
        raise ValueError("expected full/hour/near1/near3, optionally with years/season/season_hour")
    for cells in data.values():
        if not isinstance(cells, list) or len(cells) != 60:
            raise ValueError("expected 60 daily rows per candidate")
        for day in cells:
            if (
                not isinstance(day, list)
                or len(day) != 24
                or any(v is not None and (type(v) not in (int, float) or not 0 <= v <= 1) for v in day)
            ):
                raise ValueError("each day needs 24 numeric Brier scores or nulls")
    daily = [[[data[key][d][h] for key in labels] for h in range(24)] for d in range(60)]
    decisions = choose(daily, labels)
    return {"selected": [r["selected"] for r in decisions], "by_hour": decisions, "automatic_release": False}


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input", type=Path)
    args = cli.parse_args(argv)
    try:
        payload = json.loads(
            args.input.read_text(encoding="utf-8-sig"), object_pairs_hook=_unique, parse_constant=_reject
        )
        print(json.dumps(select_hours(payload), allow_nan=False))
    except (ValueError, TypeError, OverflowError, OSError) as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())

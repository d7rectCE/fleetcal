"""Stream one complete period of detector scores from JSONL, for one model or a fleet.

First row has addresses, horizon and history (one complete maxima mapping per past period).
Each subsequent row supplies tick and scores for every named address. A null means observed
without any flag. Missing data must never be serialized as null. Scores use binary64.
Decisions are advisory. A failed or truncated stream never supplies a reference period.
"""

import argparse
import json
import math
import os
import sys
from fractions import Fraction

from spending import Panel


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate key")
    return result


def numeric(raw):
    value = float(raw)
    underflow = value == 0 and any(c in "123456789" for c in raw.lower().partition("e")[0])
    if not math.isfinite(value) or underflow:
        raise ValueError("score outside binary64 range")
    return value


def load(raw, expected):
    value = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique, parse_float=numeric, parse_constant=numeric)
    if not isinstance(value, dict) or set(value) != expected:
        raise ValueError("expected fields " + ", ".join(sorted(expected)))
    return value


def complete(mapping, addresses):
    if not isinstance(mapping, dict) or set(mapping) != set(addresses):
        raise ValueError("need exactly one explicit value per address")
    return [mapping[name] for name in addresses]


def make_panel(header, reviewed):
    names = header["addresses"]
    if not isinstance(names, list) or not names or not all(isinstance(s, str) and s.strip() for s in names):
        raise ValueError("nonempty list of address names required")
    if len(set(names)) != len(names):
        raise ValueError("duplicate address")
    if not isinstance(header["history"], list):
        raise TypeError("history must be an array of complete periods")
    history = [complete(row, names) for row in header["history"]]
    return Panel(
        names, history, horizon=header["horizon"], basis="exchangeable_dominating_panels" if reviewed else "empirical"
    )


def pair(value):
    if not isinstance(value, Fraction):
        raise TypeError("expected an exact rank")
    return [value.numerator, value.denominator]


def stream(lines, reviewed):
    panel = None
    flags = proposed = approved = 0
    for raw in lines:
        if panel is None:
            header = load(raw, {"addresses", "horizon", "history"})
            panel = make_panel(header, reviewed)
            continue
        row = load(raw, {"tick", "scores"})
        scores = row["scores"]
        complete(scores, panel.order)
        active = {a: score for a, score in scores.items() if score is not None}
        for event in panel.observe(row["tick"], active):
            flags += 1
            proposed += event["would_issue"]
            approved += event["issued"]
            yield {"kind": "flag", "tick": panel.tick, **event}
    if panel is None or panel.tick != panel.horizon:
        raise ValueError("incomplete input; supply a plan and exactly horizon aligned ticks")
    yield {
        "kind": "end",
        "complete": True,
        "reviewed": reviewed,
        "history_periods": panel.denominator - 1,
        "ticks": panel.tick,
        "flags": flags,
        "would_issue": proposed,
        "issued": approved,
        "budget_units": panel.units,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--assume-exchangeable-dominating-panels",
        action="store_true",
        help="Assert joint exchangeability of complete null panels and pointwise domination of healthy test maxima. "
        "Only then issue and expose the fleet rank as p_fleet, an exact [numerator, denominator] pair. "
        "The separate charge governs admission. See protocol.json for the marginal guarantee.",
    )
    args = parser.parse_args()
    lineno = 0

    def counted():
        nonlocal lineno
        for lineno, raw in enumerate(sys.stdin.buffer, 1):
            yield raw

    try:
        for record in stream(counted(), args.assume_exchangeable_dominating_panels):
            print(json.dumps(record, default=pair, allow_nan=False), flush=True)
    except (ValueError, TypeError, RecursionError, OSError, OverflowError) as exc:
        if isinstance(exc, OSError):
            with open(os.devnull, "wb") as sink:
                os.dup2(sink.fileno(), sys.stdout.fileno())
        print(json.dumps({"line": lineno, "error": str(exc), "complete": False}), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())

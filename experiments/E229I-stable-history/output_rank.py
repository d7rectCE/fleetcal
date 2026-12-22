"""Observe a complete single-address stream of external native flag scores from JSONL."""

import argparse
import json
import math
import os
import sys
from fractions import Fraction


class OutputRank:
    """One historical maximum per qualified full period. Decisions are diagnostic by default."""

    def __init__(self, *, horizon=720, guard=192, reviewed=False):
        if type(horizon) is not int or horizon <= 0:
            raise ValueError("horizon must be a positive integer")
        if guard is not None and (type(guard) is not int or guard < 0):
            raise ValueError("invalid guard")
        if type(reviewed) is not bool:
            raise TypeError("explicit boolean required")
        self.horizon = horizon
        self.guard = guard
        self.reviewed = reviewed
        self.bank = []
        self.period_ids = []
        self.n = 0
        self.last_change = -1
        self.peak = None
        self.used = False

    def observe(self, tick, *, changed, score):
        """One synchronised fact, absent flag encoded as score=None. Ticks start at 1."""
        if type(tick) is not int or tick != self.n + 1:
            raise ValueError("missing, duplicated or out-of-order tick")
        if type(changed) is not bool:
            raise TypeError("an explicit observed regime-change indicator is required")
        if score is not None:
            try:
                valid = type(score) in (int, float) and math.isfinite(score) and float(score) == score
            except OverflowError:
                valid = False
            if not valid:
                raise ValueError("supply a finite comparable flag score or null")
        period = self.n // self.horizon
        if changed:
            self.last_change = self.n
        self.n += 1
        event = None
        if score is not None:
            self.peak = score if self.peak is None else max(self.peak, score)
            num = 1 + sum(x is not None and x >= score for x in self.bank)
            den = len(self.bank) + 1
            if len(self.bank) < 19:
                reason = "history"
            elif 20 * num > den:
                reason = "rank"
            elif self.used:
                reason = "capacity"
            else:
                self.used = True
                reason = "crossing"
            event = {
                "tick": tick,
                "period": period + 1,
                "score": score,
                "rank": [num, den],
                "p_value": None,
                "reason": reason,
                "would_issue": reason == "crossing",
                "issued": self.reviewed and reason == "crossing",
            }
            if self.reviewed:
                p = Fraction(num, den)
                value = float(p)
                event["p_value"] = math.nextafter(value, 1.0) if Fraction(value) < p else value
        if tick % self.horizon == 0:
            if len(self.bank) < 19 and (self.guard is None or self.last_change < period * self.horizon - self.guard):
                self.bank.append(self.peak)
                self.period_ids.append(period + 1)
            self.peak = None
            self.used = False
        return event


def unique(pairs):
    if len({k for k, _ in pairs}) != len(pairs):
        raise ValueError("duplicate key")
    return dict(pairs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--horizon", type=int, default=720)
    parser.add_argument("--guard", type=int, default=192)
    parser.add_argument(
        "--assume-exchangeable-maxima",
        action="store_true",
        help="Assert that each healthy test maximum and all selected reference maxima are jointly exchangeable.",
    )
    args = parser.parse_args()
    line = 0
    try:
        monitor = OutputRank(horizon=args.horizon, guard=args.guard, reviewed=args.assume_exchangeable_maxima)
        for line, raw in enumerate(sys.stdin.buffer, 1):
            row = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique)
            if not isinstance(row, dict) or set(row) != {"tick", "score", "changed"}:
                raise ValueError("expected tick, score and changed")
            event = monitor.observe(**row)
            if event is not None:
                print(json.dumps(event, allow_nan=False), flush=True)
        if not line:
            raise ValueError("empty input")
        print(
            json.dumps(
                {
                    "ticks": monitor.n,
                    "bank_periods": monitor.period_ids,
                    "complete": monitor.n % monitor.horizon == 0,
                    "reviewed": monitor.reviewed,
                }
            ),
            flush=True,
        )
    except (ValueError, TypeError, OverflowError, OSError, RecursionError) as exc:
        if isinstance(exc, OSError):
            with open(os.devnull, "wb") as sink:
                os.dup2(sink.fileno(), sys.stdout.fileno())
        print(json.dumps({"line": line, "error": str(exc)}), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())

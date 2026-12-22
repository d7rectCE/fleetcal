"""Single-period, one-detector binary panel replay. First JSONL row is the frozen plan."""

import json
import os
import sys
from fractions import Fraction


def require(condition, message):
    if not condition:
        raise ValueError(message)


def names(items):
    require(isinstance(items, list) and all(isinstance(s, str) and s.strip() for s in items), "invalid names")
    require(len(set(items)) == len(items), "duplicate address")
    return set(items)


def prob(p):
    return {"num": p.numerator, "den": p.denominator, "value": float(p)}


class BinaryPanel:
    """Complete flag lists at each aligned tick. Empty list means observed, no alarms."""

    def __init__(self, plan):
        require(
            isinstance(plan, dict) and set(plan) == {"addresses", "horizon", "detector", "cap", "history", "basis"},
            "invalid plan",
        )
        self.universe = names(plan["addresses"])
        require(self.universe, "empty panel")
        self.index = {a: i for i, a in enumerate(plan["addresses"])}
        self.horizon = plan["horizon"]
        self.cap = plan["cap"]
        require(type(self.horizon) is int and self.horizon > 0, "invalid horizon")
        require(type(self.cap) is int and 1 <= self.cap <= len(self.universe), "invalid cap")
        require(plan["basis"] in ("empirical", "exchangeable_dominating_panels"), "invalid basis")
        require(plan["detector"] in ("adwin", "ddm", "ph"), "choose a single detector")
        self.detector = plan["detector"]
        self.reviewed = plan["basis"] == "exchangeable_dominating_panels"
        rows = plan["history"]
        require(isinstance(rows, list) and len(rows) > 0, "no historical panels")
        active = {a: 0 for a in self.universe}
        count = 0
        for row in rows:
            require(isinstance(row, dict) and set(row) == {"complete_ticks", "flags"}, "invalid historical period")
            require(type(row["complete_ticks"]) is int and row["complete_ticks"] == self.horizon, "incomplete history")
            seen = names(row["flags"])
            require(seen <= self.universe, "unknown historical address")
            count += bool(seen)
            for address in seen:
                active[address] += 1
        self.local = {a: Fraction(k + 1, len(rows) + 1) for a, k in active.items()}
        self.fleet = Fraction(count + 1, len(rows) + 1)
        self.eligible = self.reviewed and self.fleet <= Fraction(1, 20 * self.cap)
        self.issued = set()
        self.tick = 0

    def observe(self, row):
        require(isinstance(row, dict) and set(row) == {"tick", "flags"}, "expect tick and flags")
        tick = row["tick"]
        require(type(tick) is int and tick == self.tick + 1 and tick <= self.horizon, "invalid or missing tick")
        seen = names(row["flags"])
        require(seen <= self.universe, "unknown address")
        out = []
        for a in sorted(seen, key=self.index.__getitem__):
            issue = self.eligible and a not in self.issued and len(self.issued) < self.cap
            if issue:
                self.issued.add(a)
            out.append(
                {
                    "address": a,
                    "local_rank": prob(self.local[a]),
                    "fleet_rank": prob(self.fleet),
                    "p_fleet": prob(self.fleet) if self.reviewed else None,
                    "issued": issue,
                }
            )
        self.tick = tick
        return {"tick": tick, "detector": self.detector, "flags": out, "slots_left": self.cap - len(self.issued)}


def unique(pairs):
    require(len({k for k, _ in pairs}) == len(pairs), "duplicate JSON key")
    return dict(pairs)


def main():
    monitor = None
    line = 0
    try:
        for line, raw in enumerate(sys.stdin.buffer, 1):
            item = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique)
            if monitor is None:
                monitor = BinaryPanel(item)
            else:
                try:
                    print(json.dumps(monitor.observe(item), allow_nan=False), flush=True)
                except OSError:
                    # Do not retry a partial write on interpreter shutdown.
                    with open(os.devnull, "wb") as sink:
                        os.dup2(sink.fileno(), sys.stdout.fileno())
                    raise
        require(monitor is not None and monitor.tick == monitor.horizon, "incomplete period or missing plan")
    except (ValueError, TypeError, RecursionError, OSError) as exc:
        print(json.dumps({"line": line, "error": str(exc)}), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Review the reference first, then annotate every original River update. No suppression."""

import argparse
import json
import sys
from contextlib import nullcontext
from fractions import Fraction

from fleetcal import FleetCal
from fleetcal.annotate_score import DETECTORS
from fleetcal.readiness import audit_reference, triage


def _item(raw):
    r = json.loads(raw)
    if type(r) is not dict or type(r.get("time")) is not int or type(r.get("x")) not in (int, float):
        raise ValueError("expected integer time and numeric x")
    return r["time"], r["x"]


class ReviewStream:
    """One preassigned detector on one stream for one fixed horizon, with a separate reference."""

    def __init__(self, reference, *, detector, step, cycle, horizon, streams, periods, seed=None, flag_attempts=65536):
        if detector not in DETECTORS or type(periods) is not int or periods < 1:
            raise ValueError("invalid plan")
        if seed is not None and (type(seed) is not int or seed < 0):
            raise ValueError("invalid seed")
        ref = list(reference)
        if not ref:
            raise ValueError("empty reference")
        self.reference = audit_reference(
            [v for _, v in ref],
            [t for t, _ in ref],
            detector=detector,
            step=step,
            cycle=cycle,
            streams=streams,
            seed=None if seed is None else [seed, 1],
        )
        self.monitor = FleetCal(
            DETECTORS[detector](),
            horizon=horizon,
            flag_calibration=True,
            flag_attempts=flag_attempts,
            seed=None if seed is None else [seed, 2],
        )
        self.q = Fraction(1, 20 * streams * periods)
        limit = self.monitor.flag_limit
        if not limit:
            raise ValueError("horizon too short for an alarm")
        needed = limit * self.q.denominator - 1
        self.reachable = min(self.monitor.flag_cap, flag_attempts) >= needed
        self.plan = {
            "reference": self.reference,
            "periods": periods,
            "horizon": horizon,
            "quota": str(self.q),
            "min_accepted_for_quota": needed,
            "resolution_possible": self.reachable,
            "flag_limit": limit,
            "flag_attempts": flag_attempts,
            "accepted_limit": self.monitor.flag_cap,
        }
        self.last = None
        self.end = max(t for t, _ in ref)
        self.step = step

    def update(self, time, x):
        if type(time) is not int or time <= self.end or (self.last is not None and time != self.last + self.step):
            raise ValueError("monitoring must follow reference on a regular time grid")
        row = self.monitor.update(x)
        self.last = time
        label = triage(row, self.reference, self.q)
        if row["drift_detected"] and not self.reachable:
            label = "manual_unreachable"
        return {**row, "time": time, "review": label, "suppress": False}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("reference")
    p.add_argument("file", nargs="?", default="-")
    p.add_argument("--detector", choices=DETECTORS, default="ph")
    for k in ("step", "cycle", "horizon", "streams", "periods"):
        p.add_argument("--" + k, type=int, required=True)
    p.add_argument("--seed", type=int)
    p.add_argument("--flag-attempts", type=int, default=65536)
    opt = vars(p.parse_args(argv))
    name = opt.pop("reference")
    file = opt.pop("file")
    phase = "reference"
    line = 0
    try:
        ref = []
        with open(name, encoding="utf-8-sig") as f:
            for line, raw in enumerate(f, 1):
                ref.append(_item(raw))
        line = 0
        m = ReviewStream(ref, **opt)
        print(json.dumps(m.plan, allow_nan=False), flush=True)
        phase = "monitoring"
        with nullcontext(sys.stdin) if file == "-" else open(file, encoding="utf-8-sig") as src:
            for line, raw in enumerate(src, 1):
                print(json.dumps(m.update(*_item(raw)), allow_nan=False), flush=True)
    except (ValueError, TypeError, OverflowError, RuntimeError, OSError) as exc:
        print(json.dumps({"phase": phase, "line": line, "error": str(exc)}), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""E290: scenario costs per model over 720 hours, in units of one inspection.

Each input row is one seed and condition. a0/a1 are first-alarm rates on
unchanged/changed paths, h is the post-change first-alarm rate and d is
mean (720 - t) * 1{361 <= t <= 720}. Both h and d use ALL changed paths.
No simulated intervention changes the observed first decisions.

J(C) = intercept + retrains * C. For non-negative retraining prices C,
lo..hi is the closed interval of weak savings against every listed baseline
(blank bounds = empty; inf = unbounded). Strict savings use the same bounds
with finite endpoints excluded, except 0 if strict_at_zero=1. If strict=0
there is no strictly cheaper price. These are not confidence intervals.
"""

import csv
from fractions import Fraction as F
from itertools import product
from pathlib import Path

H, START = 720, 361
DURATION = H - START + 1
KEYS = ("seed", "k", "rho", "scenario", "method")
INPUT = (*KEYS, "a0", "a1", "h", "d")
FIELDS = (
    *INPUT,
    "pi",
    "eta",
    "u",
    "policy",
    "inspections",
    "hours",
    "intercept",
    "retrains",
    "against",
    "base_intercept",
    "base_retrains",
    "lo",
    "hi",
    "strict",
    "strict_at_zero",
)


def _interval(rule, baselines):
    """Intersect J <= baseline half-lines exactly for the supplied decimal inputs."""
    a, b = rule
    lo, hi = F(0), None
    tied = False
    strict_at_zero = True
    for x, y in baselines:
        strict_at_zero &= a < x
        if b == y:
            if a > x:
                return None
            tied |= a == x
        elif b > y:
            cap = (x - a) / (b - y)
            hi = cap if hi is None else min(hi, cap)
        else:
            lo = max(lo, (x - a) / (b - y))
    if hi is not None and hi < lo:
        return None
    strict = not tied and (hi is None or lo < hi)
    return lo, hi, strict, strict_at_zero


def _baselines(pi, eta, u):
    # Scheduled refits cost C even at t=720. Only the first one after onset
    # mitigates loss, starting the next hour; later refits do not compound.
    result = {}
    for step in (168, 360, 720):
        first = ((START + step - 1) // step) * step
        d = max(0, H - first)
        result[f"every_{step}"] = (u * pi * (DURATION - eta * d), F(H // step))
    result["none"] = (u * pi * DURATION, F(0))
    return result


def _rates(row):
    rates = tuple(F(row[key]) for key in ("a0", "a1", "h", "d"))
    a0, a1, h, d = rates
    if not (0 <= a0 <= 1 and 0 <= h <= a1 <= 1):
        raise ValueError(f"Invalid first-alarm rates: {row}")
    # Allow final decimal rounding of the independent CSV summaries.
    if d < 0 or (h == 0 and d != 0) or d > (H - START) * h + F("1e-10"):
        raise ValueError(f"Invalid mean avoidable hours: {row}")
    return rates


def _rows(row):
    a0, a1, h, d = _rates(row)
    for pi, eta, u in product((F("0.01"), F("0.1")), (F(1), F("0.5")), map(F, ("0.01", "0.1", "1", "10"))):
        inspections = (1 - pi) * a0 + pi * a1
        hours = pi * (DURATION - eta * d)
        intercept = inspections + u * hours
        base = _baselines(pi, eta, u)
        groups = {name: [line] for name, line in base.items()}
        groups["schedules"] = [line for name, line in base.items() if name != "none"]
        groups["all"] = list(base.values())
        # Ideal inspection recognizes a true post-change alarm. The alternative
        # retrains on every alarm, even if early or false, with no added benefit.
        for policy, retrains in (("confirmed", pi * h), ("any", inspections)):
            for against, lines in groups.items():
                interval = _interval((intercept, retrains), lines)
                if interval is None:
                    bounds = ("", "", 0, 0)
                else:
                    lo, hi, strict, at_zero = interval
                    bounds = (float(lo), "inf" if hi is None else float(hi), int(strict), int(at_zero))
                reference = tuple(map(float, lines[0])) if len(lines) == 1 else ("", "")
                yield (
                    *(row[name] for name in INPUT),
                    float(pi),
                    float(eta),
                    float(u),
                    policy,
                    float(inspections),
                    float(hours),
                    float(intercept),
                    float(retrains),
                    against,
                    *reference,
                    *bounds,
                )


def build(root: Path) -> None:
    """Read econ_input.csv and write 192 economic comparisons per input row."""
    with (root / "econ_input.csv").open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        if not set(INPUT).issubset(reader.fieldnames or ()):
            raise ValueError(f"Expected input columns: {INPUT}")
        rows = list(reader)
    if not rows:
        raise ValueError("Empty economics input")
    seen = set()
    for row in rows:
        key = tuple(row[name] for name in KEYS)
        if key in seen or not all(key):
            raise ValueError(f"Duplicate or missing condition: {key}")
        seen.add(key)
        _rates(row)
    with (root / "economics.csv").open("w", encoding="utf-8", newline="") as out:
        writer = csv.writer(out)
        writer.writerow(FIELDS)
        for row in rows:
            writer.writerows(_rows(row))


def check() -> None:
    """Pure arithmetic and output-schema checks; no I/O or random draws."""
    assert _baselines(F(1), F(1), F(1)) == {
        "every_168": (144, 4),
        "every_360": (360, 2),
        "every_720": (360, 1),
        "none": (360, 0),
    }
    assert _baselines(F(1), F("0.5"), F(1))["every_168"] == (252, 4)
    assert _interval((1, 1), [(0, 2), (4, 0)]) == (1, 3, True, False)
    assert _interval((1, 1), [(0, 2), (2, 0)]) == (1, 1, False, False)
    assert _interval((1, 1), [(0, 2), (1, 0)]) is None
    assert _interval((1, 1), [(0, 1)]) is None
    assert _interval((0, 0), [(0, 0)]) == (0, None, False, False)
    assert _interval((0, 0), [(1, 0)]) == (0, None, True, True)
    row = dict.fromkeys(KEYS, "example") | {"a0": "0.1", "a1": "1", "h": "0.5", "d": "100"}
    rows = [dict(zip(FIELDS, values, strict=True)) for values in _rows(row)]
    assert len(rows) == 192
    sample = [r for r in rows if (r["pi"], r["eta"], r["u"], r["against"]) == (0.1, 1, 1, "none")]
    confirmed, any_alarm = sample
    assert confirmed["inspections"] == 0.19 and confirmed["hours"] == 26
    assert confirmed["retrains"] == 0.05 and any_alarm["retrains"] == 0.19
    assert (confirmed["lo"], confirmed["hi"], confirmed["strict_at_zero"]) == (0, 196.2, 1)

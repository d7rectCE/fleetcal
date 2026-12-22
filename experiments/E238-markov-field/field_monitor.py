"""E238. Label-blind blocks and separate, retrospectively selected planned tests."""

import hashlib
import sys
from decimal import ROUND_CEILING, Context, Decimal
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
NIGHT = CODE / "docs/research/markov-selective/night"
E233 = HERE.parent / "E233-block-labels"
E234 = HERE.parent / "E234-flag-ceiling"
sys.path[:0] = [str(CODE), str(E234)]

from engine import DETECTORS, reference

from fleetcal.markov import MarkovMonitor

H = 720
W = 192
C = 145
T = 336
Q = Fraction(1, 2000)
FILTERS = ("or", *DETECTORS)
RULES = ("standalone", *FILTERS)
CEILING = Context(prec=15, rounding=ROUND_CEILING)


def check(condition, message):
    if not condition:
        raise ArithmeticError(message)


def stop():
    if (NIGHT / "STOP").exists() or (HERE / "STOP").exists():
        raise InterruptedError("STOP requested")


def compact(p):
    """Keep 15 significant decimal digits, rounding up even for tiny p."""
    if p == 1:
        return "1"
    return str(CEILING.divide(Decimal(p.numerator), Decimal(p.denominator)))


def hash_value(h, p):
    for value in (p.numerator, p.denominator):
        b = value.to_bytes((value.bit_length() + 7) // 8)
        h.update(len(b).to_bytes(4))
        h.update(b)


def flags_for(control):
    ticks = [[] for _ in control]
    for name, points in zip(DETECTORS, reference(control), strict=True):
        for t in points:
            ticks[t - 1].append(name)
    return ticks


def matches(rule, names):
    return rule == "standalone" or (bool(names) if rule == "or" else rule in names)


def readings(ref, control, flags, planned, rule):
    api = MarkovMonitor(
        {"x": ref},
        horizon=len(control),
        alpha="1/2000",
        p=("3/50", "33/50"),
        q=("9/50", "39/50"),
        delta=0,
        mode="planned" if planned else "continuous",
        c=C if planned else None,
        T=T if planned else None,
        sources=DETECTORS,
        require_flag=rule != "standalone",
    )
    for t, (bit, names) in enumerate(zip(control, flags, strict=True), 1):
        mask = names if rule in ("standalone", "or") else [n for n in names if n == rule]
        yield api.update("x", t, str(t), int(bit), mask)
    api.close()


def first_decisions(crossings, flags, planned):
    sources = {n for i, names in enumerate(flags, 1) if i >= C for n in names} if planned else None
    return {
        rule: next((t for t in crossings if matches(rule, sources if planned else flags[t - 1])), None)
        for rule in RULES
    }


def evaluate(ref, control, start, *, planned=False, audit_rules=()):
    """No anchor or future observations enter the continuous monitor, even after its first issue."""
    stop()
    check(len(ref) == H and len(control) == (T if planned else H), "invalid block")
    flags = flags_for(control)
    crossings = []
    issued = []
    events = []
    series = []
    digest = hashlib.sha256()
    fixed = None
    for r in readings(ref, control, flags, planned, "standalone"):
        hash_value(digest, r.p_now)
        display = compact(r.p_now)
        series.append(display)
        check(r.threshold == Q and (r.p_fixed is not None) == (planned and r.tick == T), "decision source")
        if r.flags:
            events.append([r.tick, start + r.tick - 1, list(r.flags), display])
        if r.p_fixed is not None:
            fixed = r.p_fixed
        value = r.p_fixed if planned else r.p_now
        if value is not None and value <= Q:
            crossings.append(r.tick)
        if r.alert:
            issued.append(r.tick)
    alerts = first_decisions(crossings, flags, planned)
    check(issued == crossings[:1], "standalone issue")
    exact = digest.hexdigest()
    for rule in audit_rules:
        other = hashlib.sha256()
        seen = []
        for r in readings(ref, control, flags, planned, rule):
            hash_value(other, r.p_now)
            if r.tick == len(control):
                check(r.p_fixed == fixed, "p_fixed differs")
            if r.alert:
                seen.append(r.tick)
        check(other.hexdigest() == exact and seen == [t for t in [alerts[rule]] if t is not None], f"API {rule}")
    return {
        "start": start,
        "p_now": series,
        "exact_now_sha256": exact,
        "flags": events,
        "raw_first": {n: next((t for t, _, names, _ in events if matches(n, names)), None) for n in FILTERS},
        "crossings": crossings,
        "alerts": alerts,
        "p_fixed": str(fixed) if fixed is not None else None,
        "active_flags": sorted({n for t, _, names, _ in events if t >= C for n in names}) if planned else None,
    }


def batch(start, bits):
    """One preceding reference plus complete blocks, with all coordinates in the original file."""
    check(len(bits) % H == 0 and start >= H, "batch alignment")
    return [
        evaluate(bits[j - H : j], bits[j : j + H], start + j - H, audit_rules=("or",) if start + j - H == H else ())
        for j in range(H, len(bits), H)
    ]


def compare_river(block, old):
    check(block["start"] == old["start"], "E233 block")
    for n in (*DETECTORS[:3], "or"):
        found = [t for t, _, names, _ in block["flags"] if matches(n, [v for v in names if v in DETECTORS[:3]])]
        check(found == old["flags"][n], f"E233 flags {n} at {block['start']}")

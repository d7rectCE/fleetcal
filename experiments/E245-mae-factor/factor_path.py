"""Replay one ordered path, with no change date or release state inside the monitors."""

import hashlib
from fractions import Fraction as F

from factor_grid import H, stop
from gap_path import history, version
from mae_exact import Prefix, upper_p
from mae_exact import crossing as old_crossing
from schedule import check

from fleetcal.mae_factor import MAEFactorMonitor

ARMS = ("current", "switched")
RULES = ("E242", "cheap", "full")
MODES = ("flags", "standalone")
Q = F(1, 2000)


def fingerprint(f):
    """SHA256 of a reduced integer pair, each limb length-prefixed big endian."""
    h = hashlib.sha256()
    for x in f.as_integer_ratio():
        b = x.to_bytes((x.bit_length() + 7) // 8)
        h.update(len(b).to_bytes(4))
        h.update(b)
    return h.hexdigest()


def firsts(events):
    result = {rule: dict.fromkeys(MODES) for rule in RULES}
    for r in events:
        for rule in RULES:
            if r["crossing"][rule]:
                for mode in MODES:
                    if result[rule][mode] is None and (mode == "standalone" or r["flags"]):
                        result[rule][mode] = r["tick"]
    return result


def compare(stream):
    full = MAEFactorMonitor(mode="full", horizon=H, quota=Q)
    cheap = MAEFactorMonitor(mode="cheap", horizon=H, quota=Q)
    old = Prefix()
    total_r = F()
    out = []
    for i, (a, b, y, names) in enumerate(stream, 1):
        stop()
        r = full.update(a, b, y, tick=i)
        c = cheap.update(a, b, y, tick=i)
        z, g = old.add(a, b, y)
        total_r += z * z
        u = old.u or 1
        check(
            (r.S, r.V, r.R, r.scale, r.nonzero_gaps)
            == (old.total_z / u, old.total_g2 / u**2, total_r / u**2, old.u, old.different),
            "scale or sums",
        )
        check((r.S, r.V, r.R, r.scale) == (c.S, c.V, c.R, c.scale), "cheap path")
        previous = old.fixed()
        sq = F(*previous)
        bound = c.p_bound_squared
        check(sq == c.p_e242_squared == r.p_e242_squared and bound == r.p_bound_squared <= sq, "exact squares")
        crossed = {"E242": old_crossing(previous), "cheap": c.crossing, "full": r.crossing}
        check(crossed["E242"] == r.e242_crossing == c.e242_crossing == (sq <= Q**2), "old")
        check(c.crossing == r.bound_crossing == (bound <= Q**2), "cheap")
        check(r.crossing == (r.bound_crossing or r.full_crossing is True), "full")
        check(crossed["E242"] <= c.crossing <= r.crossing and 0 < r.p_now <= c.p_now, "nesting")
        check(0 <= r.mixture_lower <= r.mixture_upper and not (r.unresolved and r.crossing), "enclosure")
        if r.mixture_lower * Q >= 1:
            check(r.crossing, "missed certified comparison")
        if r.mixture_upper * Q < 1:
            check(not r.crossing, "unauthorized crossing")
        out.append(
            {
                "tick": i,
                "flags": names,
                "loss_A": str(abs(a - y)),
                "loss_B": str(abs(b - y)),
                "g": str(g),
                "Z": str(z),
                "sum_Z": str(old.total_z),
                "u": str(old.u) if old.u else None,
                "S": str(r.S),
                "V": str(r.V),
                "R": str(r.R),
                "nonzero": r.nonzero_gaps,
                "p": {"E242": upper_p(previous), "cheap": str(c.p_now), "full": str(r.p_now)},
                "squared_sha256": {"E242": fingerprint(sq), "cheap": fingerprint(bound)},
                "E": [str(r.mixture_lower), str(r.mixture_upper)],
                "bits": r.precision_bits,
                "unresolved": r.unresolved,
                "crossing": crossed,
            }
        )
    return out


def replay(usable, arm):
    labels = history(usable, arm)
    stream = (
        (F(r[version(i, arm)]["mw"]), F(r["B"]["mw"]), F(r["Y"]["mw"]), names)
        for i, (r, names) in enumerate(zip(usable, labels, strict=True), 1)
    )
    return compare(stream)

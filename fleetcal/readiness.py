"""Reference checks and advisory review labels. Never suppress a River event."""

import argparse
import itertools
import json
import sys
from fractions import Fraction

import numba as nb
import numpy as np

from fleetcal._river_score import _chain, _plane, _rotate, _runs


# Same discrepancy functions as E280, with the seasonal cycle supplied by the caller.
@nb.njit(cache=True)
def cor(a, b):
    x = a - a.mean()
    y = b - b.mean()
    l = np.sqrt(np.sum(x * x) * np.sum(y * y))
    return abs(np.sum(x * y)) / l if l else 0.0


@nb.njit(cache=True)
def checks(x, c, s):
    a = x[:-1] - x[:-1].mean()
    b = x[1:] - x[1:].mean()
    sq = np.sum(a * a)
    r = b - a * np.sum(a * b) / sq if sq else b
    r2 = r * r
    power = np.sum(r2)
    return np.array(
        [
            cor(r[:-2], r[2:]),
            cor(r2[:-1], r2[1:]),
            np.sqrt((np.sum(c * r) ** 2 + np.sum(s * r) ** 2) / power) if power else 0.0,
        ]
    )


@nb.njit(cache=True)
def ll(tab):
    val = 0.0
    for i in range(len(tab)):
        for n in tab[i]:
            if n:
                val += n * np.log(n / (tab[i, 0] + tab[i, 1]))
    return val


@nb.njit(cache=True)
def binary(x):
    triples = np.zeros((4, 2), np.int64)
    half = np.zeros((4, 2), np.int64)
    for i in range(1, len(x)):
        a, b = int(x[i - 1]), int(x[i])
        half[a + 2 * (i >= len(x) // 2), b] += 1
        if i >= 2:
            triples[a + 2 * int(x[i - 2]), b] += 1
    return np.array([ll(t) - ll(t[:2] + t[2:]) for t in (triples, half)])


@nb.njit(cache=True)
def _sample(x, continuous, cycle, draws, rng):
    w = x.copy()
    if continuous:
        fit, z, radius = _plane(x)
        noise = np.empty(len(z))
        phase = 2 * np.pi * np.arange(1, len(x)) / cycle
        c, s = np.cos(phase), np.sin(phase)
        observed = checks(x, c, s)
        hits = np.ones(3, np.int64)
        if radius <= 1e-12 * max(1.0, np.max(np.abs(x))):
            return observed, hits, False
        for _ in range(draws):
            if not _rotate(w, fit, z, radius, noise, rng):
                return observed, hits, False
            hits += checks(w, c, s) >= observed - 1e-12
    else:
        counts, runs = _runs(x)
        observed = binary(x)
        hits = np.ones(2, np.int64)
        if (runs[0] <= 1 or runs[0] == counts[0]) and (runs[1] <= 1 or runs[1] == counts[1]):
            return observed, hits, False
        for _ in range(draws):
            _chain(w, x[0], counts, runs, rng)
            hits += binary(w) >= observed - 1e-12
    return observed, hits, True


def audit_reference(values, times, *, detector, step, cycle, streams=1, draws=9999, seed=None):
    """One fixed reference per stream. Times are integer offsets in a common unit."""
    if detector not in ("ph", "adwin", "ddm"):
        raise ValueError("expected ph, ddm or adwin")
    for value in (step, cycle, streams, draws):
        if type(value) is not int or not 1 <= value <= 2**31 - 1:
            raise ValueError("invalid plan")
    if cycle < 3:
        raise ValueError("cycle must be at least three")
    if np.ma.isMaskedArray(values) or np.ma.isMaskedArray(times):
        raise ValueError("masked inputs")
    raw = np.asarray(values)
    stamps = np.asarray(times)
    if (
        raw.ndim != 1
        or raw.dtype.kind not in "iuf"
        or stamps.shape != raw.shape
        or (len(stamps) and stamps.dtype.kind not in "iu")
    ):
        raise ValueError("expected equal length vectors of observations and integer times")
    x = raw.astype(float)
    ph = detector == "ph"
    if not np.isfinite(x).all() or (len(x) and np.max(np.abs(x)) > 1e50) or (not ph and not np.isin(x, [0, 1]).all()):
        raise ValueError("invalid observation")
    names = ("ar_lag2", "squared_lag1", "season") if ph else ("order2", "split")
    minimum = max({"ph": 30, "ddm": 31, "adwin": 32}[detector], cycle * 3 if ph else 0)
    family = streams * len(names)
    report = {
        "detector": detector,
        "n": len(x),
        "minimum": minimum,
        "step": step,
        "cycle": cycle,
        "streams": streams,
        "status": "insufficient",
        "checks": {},
        "threshold": str(Fraction(1, 20 * family)),
        "auto_suppress": False,
    }
    if any(int(b) - int(a) != step for a, b in itertools.pairwise(stamps)):
        report["reason"] = "irregular_time"
    elif len(x) < minimum:
        report["reason"] = "short_reference"
    elif draws + 1 < 20 * family:
        report["reason"] = "rank_resolution"
    else:
        observed, hits, valid = _sample(x, ph, cycle, draws, np.random.default_rng(seed))
        if not valid or not np.isfinite(observed).all():
            report["reason"] = "degenerate"
            return report
        for key, stat, num in zip(names, observed, hits, strict=True):
            report["checks"][key] = {
                "statistic": float(stat),
                "p_fraction": str(Fraction(int(num), draws + 1)),
                "reject": int(num) * 20 * family <= draws + 1,
            }
        report["status"] = "incompatible" if any(c["reject"] for c in report["checks"].values()) else "no_rejection"
    return report


def triage(row, reference, quota):
    """Use E277's period correction only. All flags remain visible."""
    q = Fraction(quota)
    if not 0 < q < 1:
        raise ValueError("invalid quota")
    if row["detector"] != {"ph": "PageHinkley", "adwin": "ADWIN", "ddm": "DDM"}[reference["detector"]]:
        raise ValueError("different detector")
    if not row["drift_detected"]:
        return "no_flag"
    if reference["status"] != "no_rejection":
        return "manual_reference"
    if row["flag_status"] not in ("early_stop", "accepted_limit", "proposal_limit"):
        return "manual_resolution"
    if row["flag_status"] != "early_stop" and Fraction(row["flag_limit"], row["flag_accepted"] + 1) > q:
        return "manual_resolution"
    return "priority" if Fraction(row["flag_period_fraction"]) <= q else "routine"


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("file")
    p.add_argument("--detector", choices=["ph", "ddm", "adwin"], default="ph")
    p.add_argument("--step", type=int, required=True)
    p.add_argument("--cycle", type=int, required=True)
    p.add_argument("--streams", type=int, default=1)
    p.add_argument("--seed", type=int)
    args = p.parse_args(argv)
    try:
        with open(args.file, encoding="utf-8-sig") as f:
            rows = [json.loads(s) for s in f]
        if any(
            type(r) is not dict or type(r.get("time")) is not int or type(r.get("x")) not in (int, float) for r in rows
        ):
            raise ValueError("expected integer time and numeric x")
        result = audit_reference(
            [r["x"] for r in rows],
            [r["time"] for r in rows],
            detector=args.detector,
            step=args.step,
            cycle=args.cycle,
            streams=args.streams,
            seed=args.seed,
        )
        print(json.dumps(result, allow_nan=False))
    except (ValueError, TypeError, OverflowError, OSError) as e:
        print(json.dumps({"error": str(e)}), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

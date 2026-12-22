"""E280 conditional diagnostics on fixed-time windows and River flag replay."""

import gzip
import json
from fractions import Fraction
from pathlib import Path

import numba as nb
import numpy as np
import pandas as pd
from river import drift

from fleetcal import FleetCal
from fleetcal._river_score import _chain, _plane, _rotate, _runs

here = Path(__file__).resolve().parent
ny = here.parent / "E276-river-score/results/nyiso.jsonl"
scada = sorted((here.parent / "E03-scada-residuals/results").glob("*.csv.gz"))
types = (drift.PageHinkley, drift.binary.DDM, drift.ADWIN)


def windows():
    rows = [json.loads(s) for s in ny.read_text().splitlines()]
    for j, z in enumerate(("CAPITL", "CENTRL", "WEST")):
        old = [[r for r in rows if r["zone"] == z and r["detector"] == typ.__name__] for typ in types]
        yield z, np.array([r["input"] for r in old[0]]), "2025-01-01 00:00 local", old
    if len(scada) != 20:
        raise ValueError("unexpected E03 inventory")
    for p in scada:
        with gzip.open(p, "rt") as f:
            df = pd.read_csv(f, usecols=["utc_hour", "r_healthy_soft"], float_precision="round_trip")
        series = df.set_index(pd.to_datetime(df.utc_hour, utc=True))["r_healthy_soft"].reindex(
            pd.date_range("2022-01-01", periods=8760, freq="h", tz="UTC")
        )
        values = series.to_numpy(float)
        valid = np.isfinite(values)
        edges = np.diff(np.r_[0, valid.astype(int), 0])
        starts = np.flatnonzero(edges == 1)
        lengths = np.minimum(720, np.flatnonzero(edges == -1) - starts)
        if not len(starts):
            yield p.name.split(".")[0], np.empty(0), None, None
            continue
        best = np.argmax(lengths)
        i = starts[best]
        yield p.name.split(".")[0], values[i : i + lengths[best]], str(series.index[i]), None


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
def diagnostics(x, rng, B):
    fit, z, rad = _plane(x)
    w = x.copy()
    noise = np.empty(len(z))
    phase = 2 * np.pi * np.arange(1, len(x)) / 24
    c, s = np.cos(phase), np.sin(phase)
    bits = (x > 0).astype(np.float64)
    work = bits.copy()
    counts, runs = _runs(bits)
    g = checks(x, c, s)
    b = binary(bits)
    h = np.ones(5, np.int64)
    for _ in range(B):
        if rad > 1e-12 * max(1.0, np.max(np.abs(x))) and _rotate(w, fit, z, rad, noise, rng):
            h[:3] += checks(w, c, s) >= g - 1e-12
        else:
            h[:3] += 1
        _chain(work, bits[0], counts, runs, rng)
        h[3:] += binary(work) >= b - 1e-12
    return h, np.concatenate((g, b))


def check_one(x, j):
    counts, stats = diagnostics(x, np.random.default_rng([28003, j]), 9999)
    return {
        "statistics": stats.tolist(),
        "numerators": counts.tolist(),
        "reject": (counts * 115 * 20 <= 10000).tolist(),
    }


def replay(zone, x, old, j, kind, seed):
    # The second pass repeats unchanged E276 RNG and uses a fresh flag stream.
    m = FleetCal(types[kind](), seed=276100 + 10 * j + kind, flag_calibration=True, flag_seed=[seed, j, kind])
    rows = []
    scored = 0
    for t, v in enumerate(x):
        val = float(v) if not kind else int(v > 0)
        row = m.update(val)
        if old is not None:
            ref = old[kind][t]
            if (
                ref["input"] != val
                or not {k: w for k, w in ref.items() if k not in ("zone", "input")}.items() <= row.items()
            ):
                raise ValueError(f"E276 mismatch {zone} {kind} {t}")
        scored += int(row["score"] is not None)
        if row["drift_detected"]:
            rows.append(dict(zone=zone, seed=seed, **row))

    def count(k, threshold):
        return sum(Fraction(r[k]) <= threshold for r in rows)

    return {
        "detector": types[kind].__name__,
        "seed": seed,
        "scored": scored,
        "flags": len(rows),
        "old_less": sum(r["period_fraction"] != "1" for r in rows),
        "new_less": sum(r["flag_period_fraction"] != "1" for r in rows),
        "old_pass": count("period_fraction", Fraction(1, 2000)),
        "new_pass": count("flag_period_fraction", Fraction(1, 2000)),
        "zero": sum(r["flag_accepted"] == 0 for r in rows),
    }, rows


def field(emit):
    log = []
    results = {}
    for j, (zone, x, start, old) in enumerate(windows()):
        item = {"n": len(x), "start": start, "streams": []}
        results[zone] = item
        if len(x) < 30:
            continue
        item["null"] = check_one(x, j)
        for k in range(3):
            for seed in (28001, 28002):
                result, rows = replay(zone, x, old, j, k, seed)
                item["streams"].append(result)
                log.extend(rows)
        print(zone, len(x), item["null"]["numerators"], [a["flags"] for a in item["streams"][::2]], flush=True)
    emit("flags.jsonl", b"".join((json.dumps(r, allow_nan=False) + "\n").encode() for r in log))
    return results

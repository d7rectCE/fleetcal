"""E234. One contiguous PCG64 stream per (seed, law), all five flag histories."""

import hashlib
import math
import sys
from fractions import Fraction as F
from itertools import pairwise
from pathlib import Path
from time import perf_counter

import numpy as np
from numba import njit
from river import drift

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
sys.path.insert(0, str(CODE))
from tools.markov_charts import Chart

DETECTORS = ("adwin", "ddm", "ph", "cusum", "zmax")
LAWS = ("A", "B", "D")
PILOT = (23401, 23402)
MAIN = (23411, 23412)
N = 40_000
ENDS = (336, 720)
GRID = (0, 10, 30, 100, 200, 400, 800, 1200, 1600)
THRESHOLDS = ((12, 132), (15, 140), (36, 156))
CHARTS = tuple(Chart(name, F(3, 20), F(5)) for name in DETECTORS[3:])
MATRICES = np.array([[200 - a, a, 200 - b, b] for a, b in THRESHOLDS], dtype=np.int64)
LOGS = np.log(MATRICES[[0, 2], None, :] / MATRICES[None, :2, :])


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


@njit
def _generate(u, law):
    x = np.empty(u.shape, np.uint8)
    for i in range(len(x)):
        x[i, 0] = u[i, 0] < 30
        for j in range(1, 1440):
            if law == 1:
                cut = 140 if x[i, j - 1] else 15
            elif law == 2 and j >= 864:
                cut = 156 if x[i, j - 1] else 36
            else:
                cut = 132 if x[i, j - 1] else 12
            x[i, j] = u[i, j] < cut
    return x


def generate(seed, law, n):
    rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([seed, law])))
    out = np.empty((n, 1440), np.uint8)
    h = hashlib.sha256()
    for i in range(0, n, 1000):
        size = min(n - i, 1000)
        draws = rng.integers(0, 200, size=(size, 1440), dtype=np.int64)
        h.update(draws.astype("<i8", copy=False))
        out[i : i + size] = _generate(draws, law)
    return out, h.hexdigest()


@njit
def _charts(paths):
    """River operation order for PH and DDM, no fastmath. Integer chart thresholds."""
    out = np.zeros((len(paths), 5, 720), dtype=np.bool_)
    for i in range(len(paths)):
        ctl = paths[i, 720:]
        pn = dn = 0
        pm = dm = acc = 0.0
        bottom = best = math.inf
        low = sigma = 0.0
        a = b = start = 0
        for j in range(720):
            bit = int(ctl[j])
            pn += 1
            pm += (1.0 / pn) * (bit - pm)
            acc = 0.9999 * acc + (bit - pm) - 0.01
            bottom = min(bottom, acc)
            if pn >= 30 and acc - bottom > 8:
                out[i, 2, j] = True
                pn = 0
                pm = acc = 0.0
                bottom = math.inf

            dn += 1
            dm += (1.0 / dn) * (bit - dm)
            if dn > 30:
                std = math.sqrt(dm * (1.0 - dm) / dn)
                if dm + std <= best:
                    low, sigma, best = dm, std, dm + std
                if dm + std > low + 3.0 * sigma:
                    out[i, 1, j] = True
                    dn = 0
                    dm = 0.0
                    best = math.inf

            # C = (a / sqrt(51) - b) / 4. Threshold equality counts.
            a += 68 if bit else -12
            b += 1
            if a <= 0 or a * a <= 51 * b * b:
                a = b = 0
            elif a * a >= 51 * (b + 20) * (b + 20):
                out[i, 3, j] = True
                a = b = 0

            # Appending zero cannot raise any positive suffix across 5.
            if bit:
                z = 0
                for pos in range(j, start - 1, -1):
                    z += 17 if ctl[pos] else -3
                    if z > 0 and z * z >= 1275 * (j - pos + 1):
                        out[i, 4, j] = True
                        start = j + 1
                        break
    return out


def histories(paths):
    """Use River's own ADWIN helper. Its wrapper resets before the next update."""
    counts, events = [], []
    for i in range(0, len(paths), 1000):
        batch = paths[i : i + 1000]
        mask = _charts(batch)
        for row, path in enumerate(batch):
            update = drift.ADWIN()._helper.update
            for j, bit in enumerate(path[720:].tobytes()):
                if update(bit):
                    mask[row, 0, j] = True
                    update = drift.ADWIN()._helper.update
        counts.append(mask.sum(axis=2, dtype=np.uint32).ravel())
        events.append((np.flatnonzero(mask) % 720 + 1).astype(np.uint16))
    offsets = np.zeros(len(paths) * 5 + 1, dtype=np.uint32)
    np.cumsum(np.concatenate(counts), dtype=np.uint32, out=offsets[1:])
    return offsets, np.concatenate(events)


def reference(ctl):
    bits = tuple(map(int, ctl))
    result = []
    for state in (drift.ADWIN(), drift.binary.DDM(), drift.PageHinkley(mode="up", threshold=8, delta=0.01)):
        flags = []
        for tick, bit in enumerate(bits, 1):
            state.update(bit)
            if state.drift_detected:
                flags.append(tick)
        result.append(tuple(flags))
    return result + [chart.flags(bits) for chart in CHARTS]


def check_reference(x, offsets, ticks, rows):
    for i in range(rows):
        for d, expected in enumerate(reference(x[i, 720:])):
            lo, hi = offsets[5 * i + d : 5 * i + d + 2]
            check(tuple(ticks[lo:hi]) == expected, f"flag mismatch path {i}, {DETECTORS[d]}")


@njit
def components(x, offsets, ticks, logs, with_logs):
    """Compressed event order is (path, detector, ordinal). Prefix logs at each flag."""
    n = len(x)
    ordinal = np.empty(len(ticks), np.uint16)
    early = np.zeros((n, 5), np.uint16)
    count = np.zeros((n, 5, 2), np.uint16)
    quotas = np.zeros((n, 5, 2), np.float64)
    lr = np.empty((len(ticks) if with_logs else 0, 2), np.float64)
    maxima = np.full((n if with_logs else 0, 5, 2, 2), -np.inf)
    history = np.empty((721, 2), np.float64)
    for i in range(n):
        if with_logs:
            la = lb = 0.0
            for j in range(1, 1440):
                edge = 2 * x[i, j - 1] + x[i, j]
                phase = int(j >= 864)
                la += logs[phase, 0, edge]
                lb += logs[phase, 1, edge]
                if j >= 720:
                    history[j - 719, 0] = la
                    history[j - 719, 1] = lb
        for d in range(5):
            lo = int(offsets[5 * i + d])
            hi = int(offsets[5 * i + d + 1])
            prev = 0
            for p in range(lo, hi):
                t = int(ticks[p])
                if t <= prev or t > 720:
                    raise ValueError("invalid event order")
                prev = t
                k = p - lo + 1
                ordinal[p] = k
                if with_logs:
                    for z in range(2):
                        lr[p, z] = history[t, z]
                if t < 145:
                    early[i, d] += 1
                    continue
                for j in range(2):
                    if j == 0 and t > 336:
                        continue
                    count[i, d, j] += 1
                    quotas[i, d, j] += 1.0 / (k * (k + 1))
                    if with_logs:
                        for z in range(2):
                            maxima[i, d, j, z] = max(maxima[i, d, j, z], history[t, z])
    return ordinal, early, count, quotas, lr, maxima


def first_term(values, c):
    if c == 0:
        return np.isfinite(values).astype(float)
    return -np.expm1(np.minimum(0.0, math.log(c) - values))


def cell(seed, law, n):
    start = perf_counter()
    x, stream_hash = generate(seed, law, n)
    offsets, ticks = histories(x)
    values = components(x, offsets, ticks, LOGS, law == 2 or n == 2)
    elapsed = perf_counter() - start
    check_reference(x, offsets, ticks, min(8, n))
    data = dict(
        bits=np.packbits(x, axis=1),
        offsets=offsets,
        tick=ticks,
        **dict(zip(("ordinal", "early", "count", "quota", "log_lr", "max_log"), values, strict=True)),
    )
    validate(data)
    return data, {
        "seed": seed,
        "law": LAWS[law],
        "n": n,
        "stream_sha256": stream_hash,
        "engine_seconds": elapsed,
        "events": len(ticks),
        "reference_rows": min(8, n),
    }


def validate(data):
    n = len(data["bits"])
    offsets = data["offsets"]
    check(data["bits"].shape == (n, 180) and len(offsets) == 5 * n + 1, "wrong dimensions")
    check(offsets[0] == 0 and offsets[-1] == len(data["tick"]) and np.all(offsets[1:] >= offsets[:-1]), "bad CSR")
    check(np.all(np.diff(offsets).reshape(n, 5) == data["early"] + data["count"][:, :, 1]), "flag counts")
    check(np.all(data["count"][:, :, 0] <= data["count"][:, :, 1]), "deadline order")
    q = data["quota"]
    base = 1.0 + data["early"][:, :, None].astype(float)
    check(np.max(abs(q - (1 / base - 1 / (base + data["count"])))) < 1e-12, "ordinal weights")
    check(np.all((q >= 0) & (q <= 1)), "budget range")
    if len(data["max_log"]):
        check(np.all(np.isfinite(data["log_lr"])), "nonfinite LR")
        for z in range(2):
            check(np.array_equal(np.isfinite(data["max_log"][:, :, :, z]), data["count"] > 0), "empty max")


def verify_cell(data, meta):
    """Read-only check against generator, direct replay and stored event summaries."""
    validate(data)
    law = LAWS.index(meta["law"])
    x, h = generate(meta["seed"], law, meta["n"])
    check(h == meta["stream_sha256"] and np.array_equal(np.packbits(x, axis=1), data["bits"]), "generator")
    check_reference(x, data["offsets"], data["tick"], min(8, len(x)))
    actual = components(x, data["offsets"], data["tick"], LOGS, law == 2 or len(x) == 2)
    for name, value in zip(("ordinal", "early", "count", "quota", "log_lr", "max_log"), actual, strict=True):
        check(np.array_equal(value, data[name]), f"bad component {name}")


def exact_checks(data, seed, law):
    """Second scalar generator and independent rational LR on every pilot edge."""
    x = np.unpackbits(data["bits"], axis=1)
    rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([seed, law])))
    err = 0.0
    for i, path in enumerate(x):
        row = tuple(map(int, path))
        check(row[0] == (rng.integers(200) < 30), "initial bit")
        likelihoods = [F(1), F(1)]
        at = {}
        for j, (a, b) in enumerate(pairwise(row), 1):
            phase = int(j - 719 >= 145)
            model = (2 if phase else 0) if law == 2 else law
            check(b == (rng.integers(200) < THRESHOLDS[model][a]), f"generation edge {j}")
            for z in range(2):
                num, den = THRESHOLDS[2 * phase][a], THRESHOLDS[z][a]
                likelihoods[z] *= F(num, den) if b else F(200 - num, 200 - den)
            if j >= 720:
                at[j - 719] = tuple(likelihoods)
        for d in range(5):
            a, b = map(int, data["offsets"][5 * i + d : 5 * i + d + 2])
            for k, p in enumerate(range(a, b), 1):
                t = int(data["tick"][p])
                check(data["ordinal"][p] == k, "ordinal mismatch")
                for z in range(2):
                    v = at[t][z]
                    err = max(err, abs(math.log(v.numerator) - math.log(v.denominator) - data["log_lr"][p, z]))
            for window, end in enumerate(ENDS):
                flagged = [int(t) for t in data["tick"][a:b] if 145 <= t <= end]
                for z in range(2):
                    for c in GRID:
                        target = max((max(0, 1 - c / at[t][z]) for t in flagged), default=0)
                        value = first_term(data["max_log"][i, d, window, z], c)
                        err = max(err, abs(float(target) - float(value)))
    check(err < 1e-8, f"rational check {err}")
    return float(err)

"""E270. Conditional path densities and an upper bound with a hidden onset."""

import argparse
import hashlib
import io
import json
import math
import sys
from pathlib import Path

import numba as nb
import numpy as np
from scipy.signal import lfilter
from scipy.stats import beta, t

HERE = Path(__file__).resolve().parent
RES = HERE / "results"
EARLY = HERE.parent / "E04-dependent-calibration"
CALENDAR = HERE.parent / "E04E-calendar-seasonality"
SEEDS = (27011, 27012)
N = (80000, 120000)
BATCH = 500
PRE = 350 + 2160
H = 720
Q = 0.0005
TIMES = np.array([96, 144, 192, 240, 288, 336, 384, 480, 576, 720])
RATIOS = np.array([1.5, 1.25, 1.75, 2.0])
CELLS = [(1.5, int(d)) for d in TIMES] + [(float(r), 192) for r in RATIOS[1:]]
COUNT = 2 * len(SEEDS) * len(CELLS)
GRID = np.arange(1, 2001) / 2000.0
EPS = math.sqrt(math.log(2 * COUNT * 2000 / 0.04) / (2 * N[1]))
TAIL = 0.01 / (2 * COUNT)
P = 0.15
AR = math.sqrt(1 - P**2)
OMEGA = 1 - 0.15 - 0.75


def stream(seed, alt, batch, k):
    return np.random.default_rng(np.random.SeedSequence([seed, alt, batch, k]))


def draw(seed, alt, batch, n):
    z = stream(seed, alt, batch, 0).standard_t(5, (n, PRE + H)) * math.sqrt(3 / 5)
    tau = stream(seed, alt, batch, 1).integers(0, 529, n)
    phase = stream(seed, alt, batch, 2).integers(0, 168, n)
    return z, tau, phase


@nb.njit(nogil=True)
def forward(z, starts, alt):
    out = np.empty((len(z), 13))
    for j in range(len(z)):
        tau = starts[j]
        v = 1.0
        x = 0.0
        for i in range(PRE + tau):
            e = z[j, i] * math.sqrt(v)
            x = P * x + AR * e
            v = OMEGA + 0.15 * e**2 + 0.75 * v
        for ri, r in enumerate(RATIOS):
            limit = H - tau if ri == 0 else 192
            latent = x
            variance = v
            prev0 = x
            prev1 = x
            v0 = v
            v1 = v
            total = 0.0
            pos = 0
            for k in range(limit):
                e = z[j, PRE + tau + k] * math.sqrt(variance)
                latent = P * latent + AR * e
                variance = OMEGA + 0.15 * e**2 + 0.75 * variance
                y = latent * r if alt else latent
                a = (y - P * prev0) / AR
                b = (y / r - P * prev1) / AR
                total += (
                    0.5 * math.log(v0 / v1)
                    - math.log(r)
                    + 3 * (math.log1p(a * a / (3 * v0)) - math.log1p(b * b / (3 * v1)))
                )
                prev0 = y
                prev1 = y / r
                v0 = OMEGA + 0.15 * a * a + 0.75 * v0
                v1 = OMEGA + 0.15 * b * b + 0.75 * v1
                if ri == 0 and k + 1 == TIMES[pos]:
                    out[j, pos] = total
                    pos += 1
            if ri == 0:
                for m in range(pos, len(TIMES)):
                    out[j, m] = total
            else:
                out[j, 9 + ri] = total
    return out


def envelope(log_lr, b):
    # For L>c the sum is count - c * sum(1/L). Avoid very small L.
    x = np.sort(log_lr)
    c = GRID / b
    cut = np.log(c)
    tail = x[x > cut[0]]
    start = np.searchsorted(tail, cut, side="right")
    total = np.r_[np.cumsum(np.exp(-tail[::-1]))[::-1], 0.0]
    return GRID + (len(tail) - start - c * total[start]) / len(x)


def direct(noise, tau, phase, alt):
    # Recover the path from the observed signed error and the public calendar.
    sys.path.insert(0, str(CALENDAR))
    from calendar_experiment import calendar, geometry, synthetic_series

    class Fixed:
        def standard_t(self, df, size):
            assert df == 5 and size == len(noise)
            return noise / math.sqrt(0.6)

    cfg = geometry("daily_and_weekly")
    past, future = synthetic_series(Fixed(), cfg, 2160, H, phase, {"kind": "null"})
    innovations = []
    v = 1.0
    for u in noise:
        e = u * math.sqrt(v)
        innovations.append(e)
        v = OMEGA + 0.15 * e * e + 0.75 * v
    base = lfilter([AR], [1, -P], innovations)
    np.testing.assert_allclose(base[350:], np.r_[past, future], rtol=0, atol=1e-12)
    start = PRE + tau
    center, scale = calendar("daily_and_weekly", phase + 2160 + np.arange(H), "null")
    answer = []
    for r, d in CELLS:
        obs = base.copy()
        measured = center + scale * future * np.where((np.arange(H) >= tau) & bool(alt), r, 1.0)
        obs[PRE:] = (measured - center) / scale

        def density(m, obs=obs):
            row = obs.copy()
            row[start:] /= m
            err = lfilter([1, -P], [AR], row)
            var = lfilter([1], [1, -0.75], np.r_[1.0, OMEGA + 0.15 * err[:-1] ** 2])
            return t.logpdf(err[start:], 5, scale=np.sqrt(0.6 * var[start:])) - np.log(AR * m * scale[tau:])

        answer.append(float(np.sum((density(r) - density(1.0))[:d])))
    return answer


def pilot():
    errors = []
    for alt in (0, 1):
        z, _, ph = draw(27000, alt, 0, 3)
        starts = np.array([0, 144, 528])
        fast = forward(z, starts, alt)
        slow = np.array([direct(z[i], int(s), int(ph[i]), alt) for i, s in enumerate(starts)])
        errors.append(float(np.max(np.abs(fast - slow))))
        np.testing.assert_allclose(fast, slow, atol=2e-10, rtol=0)
        np.testing.assert_allclose(fast[-1, 2:10], fast[-1, 2], atol=0, rtol=0)
        for d in TIMES:
            cover = np.convolve(np.ones(529), np.ones(d))[:720]
            assert max(cover) == min(d, 529)
        for b in (Q, Q * 192 / 529):
            values = fast.ravel()
            check = GRID + np.maximum(0, 1 - (GRID / b)[:, None] * np.exp(-values)).mean(axis=1)
            np.testing.assert_allclose(check, envelope(values, b), rtol=0, atol=1e-12)
    assert COUNT == 52 and EPS < 0.009
    return {"start_hours": [1, 145, 529], "absolute_errors": errors, "log_ratios": 78, "grid_nodes": 8000}


def data(seed, alt):
    parts = []
    for j in range(N[alt] // BATCH):
        z, tau, phase = draw(seed, alt, j, BATCH)
        parts.append(np.column_stack([tau + 1, phase, forward(z, tau, alt)]))
    rows = np.concatenate(parts)
    assert rows.shape == (N[alt], 15) and np.isfinite(rows).all()
    return rows


def summary(seed, null, change):
    out = []
    for j, (r, d) in enumerate(CELLS):
        x = change[:, j + 2]
        for kind, b in (("oracle", Q), ("hidden_cap", Q * min(d, 529) / 529)):
            vals = np.r_[1.0, envelope(x, b)]
            k = int(np.argmin(vals))
            opt = float(vals[k])
            hits = int((null[:, j + 2] > -math.log(b)).sum())
            fixed = int((x > -math.log(b)).sum())
            low = beta.ppf(TAIL, hits, N[0] - hits + 1) if hits else 0.0
            up = beta.isf(TAIL, hits + 1, N[0] - hits) if hits < N[0] else 1.0
            out.append(
                {
                    "seed": seed,
                    "r": r,
                    "d": d,
                    "kind": kind,
                    "budget": b,
                    "node": k,
                    "min_grid": opt,
                    "oracle_lower": max(0.0, opt - EPS - 0.0005),
                    "upper": min(1.0, opt + EPS),
                    "check_null_hits": hits,
                    "check_null_cp": [low, up],
                    "check_alt_hits": fixed,
                }
            )
    return out


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def encode(obj):
    return (json.dumps(obj, indent=2, sort_keys=True, allow_nan=False, ensure_ascii=False) + "\n").encode()


def save(name, raw, verify):
    file = RES / name
    if verify or file.exists():
        if file.read_bytes() != raw:
            raise ValueError(f"{name} differs")
    else:
        RES.mkdir(exist_ok=True)
        with file.open("xb") as f:
            f.write(raw)
    return digest(file)


def execute(verify):
    saved = {"pilot.json": save("pilot.json", encode(pilot()), verify)}
    rows = []
    for seed in SEEDS:
        arrays = []
        for alt in (0, 1):
            arr = data(seed, alt)
            buf = io.BytesIO()
            np.save(buf, arr, allow_pickle=False)
            key = f"{seed}-{alt}.npy"
            saved[key] = save(key, buf.getvalue(), verify)
            arrays.append(arr)
            print(key, len(arr), flush=True)
        rows += summary(seed, *arrays)
    main = [r for r in rows if r["r"] == 1.5 and r["d"] == 192 and r["kind"] == "hidden_cap"]
    assert len(main) == 2
    verdict = "excluded" if all(r["upper"] < 0.8 for r in main) else "open"
    result = {
        "scope": "oracle_lower refers only to oracle at budget b, not a hidden-date test",
        "rows": rows,
        "primary": main,
        "decision": verdict,
        "counts": N,
        "epsilon": EPS,
        "cp_tail": TAIL,
        "columns": ["s", "phase"] + [f"logLR_r{r}_d{d}" for r, d in CELLS],
    }
    saved["summary.json"] = save("summary.json", encode(result), verify)
    sources = [
        HERE / "README.md",
        HERE / "run.py",
        EARLY / "scenarios.py",
        CALENDAR / "calendar_experiment.py",
        HERE.parent / "E04I-calendar-envelope/calendar_envelope.py",
        HERE.parent / "E195-scale-limit/reproduce.py",
    ]
    manifest = {"inputs": {p.relative_to(HERE.parent).as_posix(): digest(p) for p in sources}, "outputs": saved}
    save("manifest.json", encode(manifest), verify)
    print(json.dumps({"decision": verdict, "primary": main}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    modes = parser.add_mutually_exclusive_group(required=True)
    for k in ("pilot", "run", "verify"):
        modes.add_argument("--" + k, action="store_true")
    args = parser.parse_args()
    if args.pilot:
        print(pilot())
    else:
        execute(args.verify)

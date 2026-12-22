"""E151. Fixed calibration for 100 correlated addresses and shared panel summaries for E152."""

import hashlib
import json
import platform
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numba
import numpy as np
import scipy
from scipy.stats import beta, binom

from fleetcal.period import conditional_rank_bounds, strict_threshold

HERE = Path(__file__).resolve().parent
OUT = HERE / "results"
NEXT = HERE.parent / "E152-short-panel-deadlines"
LAWS = ("gaussian", "heavy", "garch")
KEYS = [f"{law}-{c}" for law in LAWS for c in (0, 1)]
M, N, A, K, H, BLOCK = 43999, 160000, 4000, 100, 720, 1024
Q, DELTA, ETA = 0.0005, 0.05 / 1200, 0.05 / 1800
J = {"ordinary": 22, "wilks": 6, "bates": 2}
RULES = (*J, "native", "closing")
THREADS = 14


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def sources():
    return {
        p.relative_to(HERE.parents[1]).as_posix(): digest(p)
        for p in (
            HERE / "README.md",
            HERE / "run.py",
            HERE.parents[1] / "fleetcal/period.py",
            NEXT / "README.md",
            NEXT / "run.py",
        )
    }


def save(p, data):
    tmp = p.with_suffix(".pending")
    tmp.write_text(json.dumps(data, sort_keys=True, indent=2, allow_nan=False) + "\n", encoding="utf-8", newline="\n")
    tmp.replace(p)


def read(p):
    return json.loads(p.read_text(encoding="utf-8"))


def bounds(x, n, eta):
    lo = np.where(x > 0, beta.ppf(eta, x, n - x + 1), 0.0)
    hi = np.where(x < n, beta.isf(eta, x + 1, n - x), 1.0)
    return lo, hi


def rng_for(key, role, idx, small=False):
    law, c = key.split("-")
    return np.random.default_rng([20261212151, LAWS.index(law), int(c), role, idx] + ([99] if small else []))


@numba.njit(nogil=True, cache=False)
def evolve(z, shared, garch):
    for i in range(len(z)):
        for k in range(z.shape[1]):
            e, v = 0.0, 1.0
            for t in range(z.shape[2]):
                w = np.sqrt(0.7) * z[i, k, t] + np.sqrt(0.3) * shared[i, t]
                if garch:
                    v = 0.05 + 0.10 * e * e + 0.85 * v
                    e = np.sqrt(v) * w
                else:
                    e = 0.7 * e + np.sqrt(0.51) * w
                z[i, k, t] = e
    return z[:, :, 512:]


def paths(rng, n, law, length=H):
    def draw(shape):
        if law == "heavy":
            a = rng.standard_t(3, size=shape)
            a /= np.sqrt(3.0)
            return a
        return rng.standard_normal(shape)

    return evolve(draw((n, K, length + 512)), draw((n, length + 512)), law == "garch")


def fit(key, small=False):
    a = np.abs(paths(rng_for(key, 0, 0, small), 1, key.split("-")[0], 2048)[0])
    return np.column_stack((a[:, :2040].reshape(K, 85, 24).mean(axis=-1), a[:, 2040:].mean(axis=1)))


def upper(a):
    return a.mean(axis=1) + 3 * a.std(axis=1)


@numba.njit(nogil=True, cache=False)
def compute(e, u):
    n = len(e)
    scores = np.empty((n, 100, 30))
    peak = np.empty((n, 100))
    mean = np.empty((n, 100))
    caps = np.full((n, 4), -np.inf)
    for i in range(n):
        for k in range(100):
            total = 0.0
            p = -np.inf
            for day in range(30):
                v = 0.0
                for t in range(day * 24, day * 24 + 24):
                    v += abs(e[i, k, t])
                v /= 24.0
                scores[i, k, day] = v
                total += v
                p = max(p, v)
                if day >= 6:
                    roll = 0.0
                    for j in range(day - 6, day + 1):
                        roll += scores[i, k, j]
                    caps[i, 1] = max(caps[i, 1], roll / 7)
                if day == 21:
                    caps[i, 2] = max(caps[i, 2], total / 22)
            peak[i, k] = p
            mean[i, k] = total / 30.0
            if p > u[k]:
                caps[i, 0] = max(caps[i, 0], p)
            caps[i, 3] = max(caps[i, 3], total / 30.0)
    return peak, mean, caps, scores


def streams(x, u):
    y = np.full((*x.shape[:2], 4, 30), -np.inf)
    y[:, :, 0] = np.where(x > u[None, :, None], x, -np.inf)
    y[:, :, 1, 6:] = np.lib.stride_tricks.sliding_window_view(x, 7, axis=-1).mean(axis=-1)
    y[:, :, 2, 21] = x[:, :, :22].mean(axis=-1)
    y[:, :, 3, 29] = x.mean(axis=-1)
    return y


def generate(key, role, idx, n, u, cuts=None, small=False):
    rng = rng_for(key, role, idx, small)
    peaks = np.empty((n, K))
    means = np.empty_like(peaks)
    panels = np.empty((n, 4))
    if role == 3:
        changed = np.empty((2, n, 2, 30))
        others = np.empty((n, 4, 30))
    for start in range(0, n, 12):
        sl = slice(start, min(n, start + 12))
        e = paths(rng, sl.stop - start, key.split("-")[0])
        peak, mean, cap, x = compute(e, u)
        peaks[sl], means[sl], panels[sl] = peak, mean, cap
        if role == 3:
            others[sl] = streams(x[:, 1:], u[1:]).max(axis=1)
            for i in range(2):
                moved = e[:, :2].copy()
                if i == 0:
                    moved[:, :, 360:] += 1.0
                else:
                    moved[:, :, 360:384] *= 2.0
                changed[i, sl] = np.abs(moved).reshape(len(e), 2, 30, 24).mean(axis=-1)
                np.testing.assert_allclose(changed[i, sl, :, :15], x[:, :2, :15], rtol=1e-13)
    if not (np.isfinite(peaks).all() and np.isfinite(means).all() and np.isfinite(panels[:, 1:]).all()):
        raise ValueError("nonfinite data")
    data = {"panels": panels}
    native = peaks > u
    if role == 1:
        data["empty"] = (~native).sum(axis=0)
        for k, raw in [("flags", np.where(native, peaks, -np.inf)), ("mean", means)]:
            # At least 22 largest values in each block suffice for the global top 22.
            j = min(len(raw), 22)
            ix = np.argpartition(raw, -j, axis=0)[-j:]
            data[k] = np.take_along_axis(raw, ix, axis=0)
            data[k + "_row"] = ix.astype(np.uint16)
        return data
    data["native"] = np.packbits(native, axis=1)
    for name, val, mask in [
        ("flags", peaks, native & (peaks > cuts["ordinary"])),
        ("mean", means, means > cuts["closing"]),
    ]:
        ix = np.flatnonzero(mask)
        data[name + "_index"] = ix.astype(np.int32)
        data[name] = val.ravel()[ix]
        # Check every censored column against the least stringent applicable cutoff.
        data[name + "_ceiling"] = np.where(mask | ((~native) if name == "flags" else False), -np.inf, val).max(axis=0)
    if role == 3:
        data.update(changed=changed, others=others)
    return data


def bank_cuts(parts):
    flags = np.sort(np.concatenate([d["flags"] for d in parts]), axis=0)
    mean = np.sort(np.concatenate([d["mean"] for d in parts]), axis=0)
    return {**{k: flags[-j] for k, j in J.items()}, "closing": mean[-22]}


def masks(d, u, cuts):
    n = len(d["panels"])
    native = np.unpackbits(d["native"], count=K, axis=1).astype(bool)
    out = {"native": native}
    for r in (*J, "closing"):
        s = "mean" if r == "closing" else "flags"
        ix = d[s + "_index"]
        v = d[s]
        mask = np.zeros(n * K, dtype=bool)
        mask[ix] = v > cuts[r][ix % K]
        if r in J:
            assert np.all(v > u[ix % K])
            assert np.all(mask.reshape(n, K) <= native)
        if r in ("ordinary", "closing"):
            assert mask.sum() == len(ix)
            assert np.all(d[s + "_ceiling"] <= cuts[r])
        out[r] = mask.reshape(n, K)
    return out


def blocks(size):
    return list(enumerate(min(size - start, BLOCK) for start in range(0, size, BLOCK)))


def fname(key, role, idx):
    return f"{key}/r{role}-{idx:03d}.npz"


def get_block(key, role, idx):
    with np.load(OUT / fname(key, role, idx), allow_pickle=False) as z:
        return {k: z[k] for k in z.files}


def store_npz(path, **data):
    tmp = path.with_suffix(".part")
    with tmp.open("wb") as stream:
        np.savez_compressed(stream, **data)
    tmp.replace(path)
    return digest(path)


def create_one(arg):
    key, role, idx, n, u, cuts = arg
    data = generate(key, role, idx, n, u, cuts)
    name = fname(key, role, idx)
    return name, store_npz(OUT / name, **data)


def loadfit(key):
    with np.load(OUT / key / "fit.npz", allow_pickle=False) as z:
        return z["fit"]


def prepare(key):
    parts = [get_block(key, 1, idx) for idx, n in blocks(M)]
    assert sum(len(d["panels"]) for d in parts) == M
    return upper(loadfit(key)), bank_cuts(parts)


def smoke():
    assert int(Q * (M + 1)) == 22
    assert sum(x <= Q for x in conditional_rank_bounds(M, DELTA)) == 2
    assert binom.cdf(5, M, Q) <= DELTA < binom.cdf(6, M, Q)
    assert bounds(np.array([46, 47]), N, ETA)[1][0] <= Q < bounds(np.array([46, 47]), N, ETA)[1][1]
    assert strict_threshold(np.arange(M, dtype=float), Q) == M - 22
    z = np.ones((1, 1, 513))
    assert np.isclose(evolve(z, np.zeros((1, 513)), False)[0, 0, 0], np.sqrt(0.51 * 0.7) / 0.3)
    print("43999 bank, j=22/6/2, audit limit 46", flush=True)
    jobs = []
    for law in LAWS:
        key = law + "-0"
        u = upper(fit(key, True))
        d = generate(key, 1, 0, 51, u, small=True)
        cuts = bank_cuts([d])
        a = generate(key, 3, 0, 24, u, cuts, True)
        e = paths(rng_for(key, 3, 0, True), 12, law)
        x = np.abs(e).reshape(12, K, 30, 24).mean(axis=-1)
        y = streams(x, u)
        np.testing.assert_allclose(a["panels"][:12], y.max(axis=(1, 3)), rtol=1e-13)
        np.testing.assert_allclose(a["others"][:12], y[:, 1:].max(axis=1), rtol=1e-13)
        m = masks(a, u, cuts)
        for r in J:
            assert np.array_equal(m[r][:12], y[:, :, 0].max(axis=2) > cuts[r])
        assert np.array_equal(m["closing"][:12], y[:, :, 3, -1] > cuts["closing"])
        for i in range(7):
            jobs.append((key, i, u, cuts))

    def one(j):
        key, i, u, cuts = j
        return generate(key, 2, i, 128, u, cuts, True)["panels"].shape

    t = time.perf_counter()
    with ThreadPoolExecutor(THREADS) as ex:
        assert all(shape == (128, 4) for shape in list(ex.map(one, jobs)))
    print("Smoke 2688 panels, seconds", time.perf_counter() - t)


def first_stats(first):
    early = first <= 360
    post = (first > 360) & (first <= 720)

    def by(h):
        return int((post & (first <= h)).sum())

    n = len(first)
    p = post.mean()
    eps = np.sqrt(np.log(40) / (2 * n))
    return {
        "early": int(early.sum()),
        "by384": by(384),
        "by528": by(528),
        "post": by(720),
        "miss": int((first > 720).sum()),
        "interval": [max(0.0, float(p - eps)), min(1.0, float(p + eps))],
        "delay": float(np.median(first[post] - 361)) if post.any() else None,
    }


def per_cell(key):
    u, cuts = prepare(key)
    counts = {r: np.zeros(K, dtype=int) for r in RULES}
    hist = {r: np.zeros(K + 1, dtype=int) for r in RULES}
    healthy = {r: 0 for r in RULES}
    first = {r: [] for r in RULES}
    for role, size in [(2, N), (3, A)]:
        for i, n in blocks(size):
            d = get_block(key, role, i)
            assert len(d["panels"]) == n
            for r, mask in masks(d, u, cuts).items():
                if role == 2:
                    counts[r] += mask.sum(axis=0)
                    hist[r] += np.bincount(mask.sum(axis=1), minlength=K + 1)
                else:
                    healthy[r] += int(mask[:, 2:].sum())
                    x = d["changed"]
                    yes = x > u[None, None, :2, None]
                    if r in J:
                        yes &= x > cuts[r][None, None, :2, None]
                    if r == "closing":
                        yes[:] = False
                        yes[:, :, :, -1] = x.mean(axis=-1) > cuts[r][:2]
                    first[r].append(np.where(yes.any(axis=-1), (yes.argmax(axis=-1) + 1) * 24, 721))
    result = {}
    for r in RULES:
        x = counts[r]
        h = hist[r]
        assert h.sum() == N and h @ np.arange(K + 1) == x.sum()
        low, hi = bounds(x, N, ETA if r in J else 0.05)
        times = np.concatenate(first[r], axis=1)
        assert times.shape == (2, A, 2)
        assert np.array_equal(times[0] <= 360, times[1] <= 360)
        result[r] = {
            "false": x.tolist(),
            "hist": h.tolist(),
            "lower": low.tolist(),
            "upper": hi.tolist(),
            "mean": float(x.sum() / N),
            "any": float(h[1:].sum() / N),
            "three": float(h[3:].sum() / N),
            "sum_U": float(hi.sum()),
            "sum_L": float(low.sum()),
            "max_U": float(hi.max()),
            "within": int((hi <= Q).sum()),
            "above": int((low > Q).sum()),
            "point_above": int((x > N * Q).sum()),
            "healthy": healthy[r],
            "bias": first_stats(times[0]),
            "burst": first_stats(times[1]),
            "active": bool(x.sum() or (times <= 720).any()),
        }
    return result


def summarize():
    rows = {key: per_cell(key) for key in KEYS}
    verdict = {}
    for r in J:
        cases = [d[r] for d in rows.values()]
        a = sum(x["within"] for x in cases)
        b = sum(x["above"] for x in cases)
        verdict[r] = {
            "within": a,
            "above": b,
            "open": 600 - a - b,
            "active": all(x["active"] for x in cases),
            "pass": a == 600 and all(x["active"] for x in cases),
        }
    return {"cells": rows, "verdict": verdict}


def main(verify):
    status = OUT / "status.json"
    versions = [platform.python_version(), np.__version__, scipy.__version__, numba.__version__]
    if not status.exists():
        if verify or OUT.exists():
            raise FileExistsError("Unregistered results")
        OUT.mkdir()
        state = {"sources": sources(), "versions": versions, "artifacts": {}, "state": "running", "seconds": 0.0}
        save(status, state)
    state = read(status)
    assert state["sources"] == sources() and state["versions"] == versions
    assert state["state"] == ("complete" if verify else "running")
    assert all(digest(OUT / k) == v for k, v in state["artifacts"].items())
    if not verify:
        t = time.perf_counter()
        elapsed = state["seconds"]
        evolve(np.zeros((1, 1, 513)), np.zeros((1, 513)), False)

        def checkpoint():
            state["seconds"] = elapsed + time.perf_counter() - t
            save(status, state)

        def make(ex, jobs):
            for i, (name, sha) in enumerate(ex.map(create_one, jobs)):
                state["artifacts"][name] = sha
                if i % 16 == 0 or i + 1 == len(jobs):
                    checkpoint()
                    print(name, i + 1, "/", len(jobs), round(state["seconds"], 1), flush=True)

        with ThreadPoolExecutor(THREADS) as ex:
            for key in KEYS:
                folder = OUT / key
                folder.mkdir(exist_ok=True)
                name = key + "/fit.npz"
                if name not in state["artifacts"]:
                    state["artifacts"][name] = store_npz(OUT / name, fit=fit(key))
                    checkpoint()
                u = upper(loadfit(key))
                make(ex, [(key, 1, i, n, u, None) for i, n in blocks(M) if fname(key, 1, i) not in state["artifacts"]])
                u, cuts = prepare(key)
                make(
                    ex,
                    [
                        (key, r, i, n, u, cuts)
                        for r, size in [(2, N), (3, A)]
                        for i, n in blocks(size)
                        if fname(key, r, i) not in state["artifacts"]
                    ],
                )
        assert sources() == state["sources"]
    result = summarize()
    if verify:
        assert result == read(OUT / "summary.json")
    else:
        save(OUT / "summary.json", result)
        state["artifacts"]["summary.json"] = digest(OUT / "summary.json")
        state["state"] = "complete"
        checkpoint()
    print(result["verdict"])


if __name__ == "__main__":
    if not __debug__ or sys.argv[1:] not in (["--run"], ["--smoke"], ["--verify"]):
        raise SystemExit("use --smoke, --run or --verify with assertions enabled")
    if sys.argv[1] == "--smoke":
        smoke()
    else:
        main(sys.argv[1] == "--verify")

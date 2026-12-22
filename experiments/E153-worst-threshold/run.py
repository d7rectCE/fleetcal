"""Independent check of fixed E151 thresholds under homogeneous synthetic marginals."""

import importlib.util
import platform
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numba
import numpy as np
import scipy

HERE = Path(__file__).resolve().parent
OUT = HERE / "results"
src = HERE.parent / "E151-h100-fixed-bank" / "run.py"
spec = importlib.util.spec_from_file_location("e151", src)
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
N = 4_000_000
BLOCK = 10_000
ALPHA = 0.05 / 9
Q = base.Q
rules = list(base.J)


def cutoffs():
    status = base.read(base.OUT / "status.json")
    assert status["state"] == "complete" and status["sources"] == base.sources()
    for name, h in status["artifacts"].items():
        if "/r1-" in name or name.endswith("fit.npz"):
            assert base.digest(base.OUT / name) == h
    data = {}
    for law in base.LAWS:
        both = [base.prepare(law + "-" + str(c)) for c in range(2)]
        data[law] = {}
        for r in rules:
            levels = np.concatenate([np.maximum(u, d[r]) for u, d in both])
            assert len(levels) == 200 and np.isfinite(levels).all()
            i = int(levels.argmin())
            data[law][r] = {"cut": float(levels[i]), "cohort": i // 100, "address": i % 100 + 1}
    return data


@numba.njit(nogil=True, cache=False)
def maximum(e):
    y = np.zeros(len(e))
    for i in range(len(e)):
        for t in range(0, 720, 24):
            value = 0.0
            for j in range(24):
                value += abs(e[i, 0, t + j])
            y[i] = max(y[i], value / 24.0)
    return y


def draw(rng, law, n):
    def z(shape):
        if law == "heavy":
            return rng.standard_t(3, size=shape) / np.sqrt(3.0)
        return rng.standard_normal(shape)

    return base.evolve(z((n, 1, 1232)), z((n, 1232)), law == "garch")


def seed(law, i, smoke=False):
    return np.random.default_rng([20261212153, base.LAWS.index(law), i] + ([99] if smoke else []))


def smoke(cuts):
    lo, hi = base.bounds(np.array([1886, 1887, 2114, 2115]), N, ALPHA)
    assert hi[0] <= Q < hi[1] and lo[2] <= Q < lo[3]
    for law in base.LAWS:
        rng = seed(law, 0, True)
        e = draw(rng, law, 32)
        assert e.shape == (32, 1, 720) and np.isfinite(e).all()
        scores = np.abs(e).reshape(32, 30, 24).mean(axis=-1)
        np.testing.assert_allclose(maximum(e), scores.max(axis=1), rtol=1e-13)
        u, d = base.prepare(law + "-0")
        p = base.paths(rng, 11, law)
        peak, _, _, sc = base.compute(p, u)
        assert np.array_equal(maximum(p[:, :1]), peak[:, 0])
        for r in rules:
            mask = (sc > u[:, None]) & (sc > d[r][:, None])
            assert np.array_equal(mask.any(axis=2), peak > np.maximum(u, d[r]))
            assert cuts[law][r]["cut"] <= np.maximum(u, d[r]).min()
        for u0, c0 in [(0.8, 1.1), (1.3, -np.inf), (2.0, 1.1)]:
            m = (scores > u0) & (scores > c0)
            assert np.array_equal(m.any(axis=1), maximum(e) > max(u0, c0))
            assert np.array_equal(m.argmax(axis=1), (scores > max(u0, c0)).argmax(axis=1))
    print("Three laws, first crossing and exact cutoffs OK", flush=True)


def jobs(cuts):
    return [
        (law, i, min(c["cut"] for c in cuts[law].values()), f"{law}-{i:03d}.npz")
        for law in base.LAWS
        for i in range(N // BLOCK)
    ]


def make(job):
    law, i, c, name = job
    rng = seed(law, i)
    y = np.empty(BLOCK)
    for j in range(0, BLOCK, 256):
        y[j : j + 256] = maximum(draw(rng, law, min(256, BLOCK - j)))
    assert np.isfinite(y).all()
    y.sort()
    size = 3000 if y[-3001] <= c else BLOCK
    return name, base.store_npz(OUT / name, maxima=y[-size:], ceiling=y[-size - 1] if size < BLOCK else -np.inf)


def collect(cuts, files):
    counts = {law: np.zeros(3, dtype=np.int64) for law in base.LAWS}
    assert len(files) == len(jobs(cuts))
    for law, i, c, name in jobs(cuts):
        assert base.digest(OUT / name) == files[name]
        with np.load(OUT / name, allow_pickle=False) as z:
            y = z["maxima"]
            assert len(y) in (3000, BLOCK) and z["ceiling"] <= c and z["ceiling"] <= y[0]
            assert np.isfinite(y).all() and (np.diff(y) >= 0).all()
            counts[law] += np.array([(y > cuts[law][r]["cut"]).sum() for r in rules])
    out = {}
    for law, x in counts.items():
        lo, hi = base.bounds(x, N, ALPHA)
        out[law] = {
            r: {
                **cuts[law][r],
                "count": int(x[j]),
                "risk": float(x[j] / N),
                "lower": float(lo[j]),
                "upper": float(hi[j]),
            }
            for j, r in enumerate(rules)
        }
    verdict = {
        r: "pass"
        if all(c[r]["upper"] <= Q for c in out.values())
        else "above"
        if any(c[r]["lower"] > Q for c in out.values())
        else "open"
        for r in rules
    }
    return {"n": N, "cells": out, "verdict": verdict}


def main(mode):
    cuts = cutoffs()
    smoke(cuts)
    if mode == "--smoke":
        return
    OUT.mkdir(exist_ok=True)
    state = OUT / "status.json"
    res = OUT / "summary.json"
    sources = {
        str(p.relative_to(HERE.parent).as_posix()): base.digest(p)
        for p in (src, base.OUT / "status.json", HERE / "run.py", HERE / "README.md")
    }
    versions = [platform.python_version(), np.__version__, scipy.__version__, numba.__version__]
    if state.exists():
        info = base.read(state)
        assert info["sources"] == sources and info["cuts"] == cuts
        if mode == "--verify" or info["state"] == "complete":
            assert info["state"] == "complete" and info["digest"] == base.digest(res)
            data = collect(cuts, info["files"])
            assert base.read(res) == data
            print(data["verdict"])
            return
        assert info["versions"] == versions
    else:
        assert mode == "--run"
        info = {"state": "running", "sources": sources, "cuts": cuts, "versions": versions, "files": {}, "seconds": 0}
        base.save(state, info)
    start = time.monotonic()
    elapsed = info["seconds"]
    with ThreadPoolExecutor(max_workers=12) as pool:
        for name, h in pool.map(make, [job for job in jobs(cuts) if job[-1] not in info["files"]]):
            info["files"][name] = h
            if len(info["files"]) % 40 == 0:
                info["seconds"] = elapsed + time.monotonic() - start
                base.save(state, info)
                print(len(info["files"]), flush=True)
    data = collect(cuts, info["files"])
    base.save(res, data)
    info.update(state="complete", digest=base.digest(res), seconds=elapsed + time.monotonic() - start)
    base.save(state, info)
    print(data["verdict"])


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ("--smoke", "--run", "--verify"):
        raise SystemExit("use --smoke, --run or --verify")
    main(sys.argv[1])

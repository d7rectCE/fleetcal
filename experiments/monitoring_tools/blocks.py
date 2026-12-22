"""Shared mechanics for the pre-specified monitoring studies. No mutable global RNG."""

import hashlib
import json
import math
import platform
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from itertools import islice
from pathlib import Path

import numba
import numpy as np
import scipy
from scipy.stats import beta

if not __debug__:
    raise RuntimeError("Run without Python optimization. Audit checks must remain enabled.")

BASE = Path(__file__).resolve().parents[2]


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def save(path, data):
    temp = path.with_suffix(".pending")
    temp.write_text(
        json.dumps(data, ensure_ascii=False, allow_nan=False, sort_keys=True, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    temp.replace(path)


def npz(path, **values):
    tmp = path.with_suffix(".part")
    with tmp.open("wb") as file:
        np.savez_compressed(file, **values)
    tmp.replace(path)
    return sha(path)


def load(path):
    with np.load(path, allow_pickle=False) as z:
        return {k: z[k] for k in z.files}


def cp(x, n, tail):
    return [float(beta.ppf(tail, x, n - x + 1)) if x else 0.0, float(beta.isf(tail, x + 1, n - x)) if x < n else 1.0]


def emp(mu, var, n, cap, tail, lower=0.0):
    # Maurer & Pontil (2009), Thm 4, one tail at a time, unbiased variance.
    v = math.log(2 / tail)
    delta = math.sqrt(max(0, 2 * var * v / n)) + 7 * (cap - lower) * v / (3 * (n - 1))
    return [max(lower, mu - delta), min(cap, mu + delta)]


def sources(paths):
    return {p.relative_to(BASE).as_posix(): sha(p) for p in paths}


def verify_source(here):
    out = here / "results"
    st = read(out / "status.json")
    assert st["state"] == "complete"
    for k, h in st["sources"].items():
        assert sha(BASE / k) == h, k
    assert st["summary_sha"] == sha(out / "summary.json")
    return st


def verify_block(here, name, st):
    path = here / "results" / name
    assert st["artifacts"][name] == sha(path), name
    return load(path)


def run(here, smoke, jobs, compute, summarize, inputs=(), workers=10, group=32):
    if len(sys.argv) != 2 or sys.argv[1] not in ("--smoke", "--run", "--verify", "--regenerate-one"):
        raise SystemExit("use --smoke, --run, --verify or --regenerate-one")
    mode = sys.argv[1]
    here = here.resolve()
    out = here / "results"
    state = out / "status.json"
    result = out / "summary.json"
    files = [Path(__file__).resolve(), here / "README.md", here / "run.py", *inputs]
    versions = [platform.python_version(), np.__version__, scipy.__version__, numba.__version__]
    todo = dict(jobs)
    assert len(todo) == len(jobs) and len(todo) > 0
    smoke()
    print(here.name, "smoke passed", flush=True)
    if mode == "--smoke":
        return
    frozen = sources(files)
    if state.exists():
        info = read(state)
        assert info["sources"] == frozen and info["expected"] == len(todo)
    else:
        assert mode == "--run" and not result.exists()
        out.mkdir(exist_ok=True)
        info = {
            "versions": versions,
            "sources": frozen,
            "expected": len(todo),
            "artifacts": {},
            "seconds": 0,
            "state": "running",
        }
        save(state, info)
    if mode == "--regenerate-one":
        assert info["state"] == "complete"
        for name in list(todo)[:: max(1, len(todo) // 3)][:3]:
            prev = verify_block(here, name, info)
            again = compute(*todo[name])
            assert prev.keys() == again.keys()
            for k, v in prev.items():
                np.testing.assert_array_equal(v, again[k])
        print("independent block replay from seed OK")
        return
    if mode == "--verify":
        assert info["state"] == "complete"
    start = time.monotonic()
    elapsed = info["seconds"]

    def write_one(name):
        values = compute(*todo[name])
        return name, npz(out / name, **values)

    if info["state"] != "complete":
        assert mode == "--run" and info["versions"] == versions
        pending = iter(name for name in todo if name not in info["artifacts"])
        with ThreadPoolExecutor(max_workers=workers) as pool:
            while batch := list(islice(pending, group)):
                for name, h in pool.map(write_one, batch):
                    info["artifacts"][name] = h
                info["seconds"] = elapsed + time.monotonic() - start
                save(state, info)
                size = len(info["artifacts"])
                if size == len(todo) or size % (group * 5) == 0:
                    print(f"{size}/{len(todo)} {info['seconds']:.1f} s", flush=True)
    assert set(todo) == set(info["artifacts"])

    def fetch(name):
        return verify_block(here, name, info)

    for name in todo:
        assert info["artifacts"][name] == sha(out / name), name
    values = summarize(fetch)
    assert frozen == sources(files)
    if info["state"] == "complete":
        assert sha(result) == info["summary_sha"]
        assert read(result) == json.loads(json.dumps(values, allow_nan=False))
    else:
        save(result, values)
        info.update(state="complete", summary_sha=sha(result), seconds=elapsed + time.monotonic() - start)
        save(state, info)
    print(here.name, mode, "OK", info["seconds"], flush=True)

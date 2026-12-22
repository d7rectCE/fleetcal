"""E231. Two independent seeds, complete driver and deterministic API cross-checks."""

import argparse
import hashlib
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from fractions import Fraction
from pathlib import Path

for v in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[v] = "1"

ROOT = Path(__file__).resolve().parent
CODE = ROOT.parents[1]
sys.path.insert(0, str(CODE))
import numpy as np
from block_engine import NAMES, H, _events, decide

from fleetcal.block_flags import BlockFlags
from fleetcal.block_tail import best_tail, tail

OUT = ROOT / "results"
SEEDS = (23101, 23102)
CELLS = ("iid", "repeat", "markov", "season", "step45", "step25", "ramp")
LABELS = (*CELLS, "repeat24")
COLUMNS = [f"{d}_{metric}" for d in NAMES for metric in ("raw", "count", "post", "strict", "confirm")] + ["mean"]
CHUNK = 1000


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def dump(path, obj):
    data = json.dumps(obj, sort_keys=True, ensure_ascii=False, allow_nan=False, indent=2).encode() + b"\n"
    if path.exists() and path.read_bytes() != data:
        raise ValueError(f"refuse to overwrite {path}")
    if not path.exists():
        path.write_bytes(data)


def size(cell):
    return 40000 if cell in CELLS[:4] or cell == "repeat24" else 4000


def generate(seed, cell, part, n):
    rng = np.random.default_rng([seed, CELLS.index(cell), part])
    if cell == "repeat":
        return np.repeat((rng.random((n, 60)) < 0.15).astype(np.int8), 24, axis=1)
    u = rng.random((n, H * 2))
    if cell == "markov":
        x = np.empty_like(u, dtype=np.int8)
        x[:, 0] = u[:, 0] < 0.15
        for t in range(1, 2 * H):
            x[:, t] = u[:, t] < 0.06 + 0.60 * x[:, t - 1]
        return x
    probs = np.full(2 * H, 0.15)
    if cell == "season":
        probs = np.where(np.arange(2 * H) % 24 < 12, 0.02, 0.28)
    if cell in ("step25", "step45"):
        probs[H + 240 :] = 0.25 if cell == "step25" else 0.45
    if cell == "ramp":
        probs[H + 240 :] = 0.15 + 0.30 * np.minimum(1, np.arange(1, 481) / 240)
    return (u < probs).astype(np.int8)


def packed(result):
    fields = []
    for name in NAMES:
        times = result["flags"][name]
        fields.extend(
            (
                times[0] if times else 0,
                len(times),
                next((v for v in times if v > 240), 0),
                result["strict"][name] or 0,
                result["confirm"][name] or 0,
            )
        )
    return [*fields, result["mean"] or 0]


def batch(seed, cell, part, n):
    x = generate(seed, cell, part, n)
    outputs = {cell: np.empty((n, len(COLUMNS)), dtype=np.int16)}
    if cell == "repeat":
        outputs["repeat24"] = np.empty_like(outputs[cell])
    for i, vec in enumerate(x):
        ref, path = vec[:H], vec[H:]
        flags = _events(path)
        outputs[cell][i] = packed(decide(ref, path, flags))
        if cell == "repeat":
            outputs["repeat24"][i] = packed(decide(ref, path, flags, 24))
    return seed, cell, part, outputs, hashlib.sha256(x.tobytes()).hexdigest()


def api_check(vec, block):
    ref, path = vec[:H], vec[H:]
    flags = _events(path)
    fast = decide(ref, path, flags, block)
    checks = 0
    for policy, grid in (("strict", None), ("confirm", 24)):
        # T=100, K=1 in its first period has exactly the desired 1/2000 cutoff.
        monitor = BlockFlags({"x": ref}, periods=100, block=block, confirm_every=grid)
        assert monitor.level == Fraction(1, 2000)
        seen = {name: [] for name in NAMES}
        issues = []
        for t, bit in enumerate(path.tolist(), 1):
            for r in monitor.update([bit], period=1, tick=t):
                if r["flags"]:
                    seen["or"].append(t)
                for name in r["flags"]:
                    seen[name].append(t)
                if r["alert"]:
                    issues.append(t)
                checks += 1
        assert seen == flags
        assert issues == ([fast[policy]["or"]] if fast[policy]["or"] else [])
    sums = vec.reshape(-1, block).sum(axis=1).tolist()
    m = H // block
    assert (fast["mean"] == 720) == (tail(sums, m) <= Fraction(1, 2000))
    # Independently test each raw gate and grid, including confirmations after the OR has stopped.
    cache = {}
    for name, times in flags.items():
        for policy in ("strict", "confirm"):
            allowed = set(times)
            if times and policy == "confirm":
                allowed.update(t for t in range(24, 721, 24) if t >= times[0])
            first = None
            for t in sorted(allowed):
                n = t // block
                if n not in cache:
                    cache[n] = n > 0 and best_tail(sums[: m + n], n)[0] * (m * (m + 1) // 2) <= Fraction(1, 2000)
                if cache[n]:
                    first = t
                    break
            assert fast[policy][name] == first
    return {"readings": checks, "prefixes": len(cache), "decisions": packed(fast)}


def pilot():
    data = {}
    for cell in CELLS:
        vec = generate(23100, cell, 0, 1)[0]
        if cell == "repeat":
            assert np.all(vec.reshape(-1, 24) == vec[::24, None])
            data["repeat24"] = api_check(vec, 24)
        data[cell] = api_check(vec, 1)
    assert np.array_equal(generate(23100, "step45", 0, 2)[0], generate(23100, "step45", 0, 1)[0])
    data["deterministic"] = api_check(
        np.array([1] * 36 + [0] * 684 + [0] * 136 + [1] * 9 + [0] * 575, dtype=np.int8), 1
    )
    assert data["deterministic"]["decisions"][19] == 144
    return data


def input_hashes():
    paths = [
        ROOT / "block_engine.py",
        ROOT / "run.py",
        *[CODE / "fleetcal" / (n + ".py") for n in ("native", "live", "block_flags", "block_tail", "online")],
    ]
    return {p.relative_to(CODE).as_posix(): digest(p) for p in paths}


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--workers", type=int, default=10)
    cli.add_argument("--pilot", action="store_true")
    cli.add_argument("--verify", action="store_true")
    args = cli.parse_args()
    start = time.monotonic()
    OUT.mkdir(exist_ok=True)
    inputs = input_hashes()
    demo = pilot()
    info = OUT / "pilot.json"
    if args.verify and not info.exists():
        raise FileNotFoundError(info)
    dump(info, demo)
    print(
        "pilot",
        len(demo),
        "fixtures",
        sum(x["prefixes"] for x in demo.values()),
        "exact prefixes",
        round(time.monotonic() - start, 1),
        flush=True,
    )
    if args.pilot:
        return
    jobs = [(s, c, i, CHUNK) for i in range(40) for c in CELLS for s in SEEDS if i * CHUNK < size(c)]
    # Only the main process writes complete parts. An interrupted run may resume from verified inputs.
    parts = OUT / "parts"
    parts.mkdir(exist_ok=True)
    if args.verify and not (parts / "inputs.json").exists():
        raise FileNotFoundError(parts)
    dump(parts / "inputs.json", inputs)

    def path(job):
        s, c, i, _ = job
        return parts / f"{s}-{c}-{i:02}.npz"

    need = [job for job in jobs if args.verify or not path(job).exists()]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(batch, *job) for job in need]
        for j, f in enumerate(as_completed(futures), 1):
            seed, cell, part, arrays, sha = f.result()
            target = path((seed, cell, part, CHUNK))
            if args.verify:
                with np.load(target, allow_pickle=False) as old:
                    assert str(old["sha"]) == sha and all(np.array_equal(old[k], v) for k, v in arrays.items())
            else:
                tmp = target.with_suffix(".writing")
                with tmp.open("wb") as stream:
                    np.savez_compressed(stream, sha=sha, **arrays)
                tmp.replace(target)
            if j % 20 == 0:
                print("parts", j, len(futures), round(time.monotonic() - start, 1), flush=True)
    assert inputs == input_hashes()
    output = {info.name: digest(info)}
    raw = {}
    for seed in SEEDS:
        for label in LABELS:
            source = "repeat" if label == "repeat24" else label
            matrices = []
            for j in range(size(source) // CHUNK):
                part_path = path((seed, source, j, CHUNK))
                with np.load(part_path, allow_pickle=False) as part:
                    matrices.append(part[label])
                    raw[part_path.stem] = str(part["sha"])
            matrix = np.concatenate(matrices)
            assert matrix.shape == (size(label), len(COLUMNS))
            target = OUT / f"{seed}-{label}.npy"
            if target.exists() or args.verify:
                assert np.array_equal(matrix, np.load(target, allow_pickle=False))
            else:
                np.save(target, matrix, allow_pickle=False)
            output[target.name] = digest(target)
    dump(
        OUT / "status.json",
        {
            "state": "complete",
            "inputs": inputs,
            "outputs": output,
            "input_bits": raw,
            "columns": COLUMNS,
            "paths": sum(size(c) for c in CELLS) * len(SEEDS),
            "plan_sha256": hashlib.sha256(
                (ROOT / "README.md").read_bytes().split(b"<!-- end-protocol -->")[0].replace(b"\\r\\n", b"\\n")
            ).hexdigest(),
        },
    )
    print("verified" if args.verify else "complete", len(jobs), round(time.monotonic() - start, 1))


if __name__ == "__main__":
    main()

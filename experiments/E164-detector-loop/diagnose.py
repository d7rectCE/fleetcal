"""Post-primary sensitivity analysis. The primary panels are never modified."""

import os

for v in ("MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ[v] = "1"
import csv
import json
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path

import numpy as np
from numba import njit
from paths import HERE, ddm, inputs, reference, rng, save_npz
from policy import METRICS, MODES, schedule, simulate
from summarize import cp, eb

R = HERE / "results" / "api"
O = HERE / "report"


@njit(cache=True)
def swapped(bits, pr):
    out = np.empty((len(bits), 2), np.int16)
    for i, row in enumerate(bits):
        for f in range(2):
            out[i, f] = ddm(pr, row, f)
    return out


def generate(job):
    folder, c, b, n = job
    target = folder / f"extra-{c}-{b:03d}.npz"
    if target.exists():
        return
    x, bits = inputs(c, 0, b, n)
    signed = np.stack([x.mean(axis=1), inputs(c, 1, b, n)[0].mean(axis=1), inputs(c, 2, b, n)[0].mean(axis=1)])
    cross = np.stack([swapped(bits, reference(p)[1]) for p in (0, 1)])
    with np.load(R / f"x-{c}-0-{b:04d}.npz") as f:
        np.testing.assert_array_equal(cross[c], f["score"][:n, :2, 7])
    save_npz(target, signed=signed, cross=cross)


def rivercheck(folder, c, n):
    from river.drift.binary import DDM

    _, y = inputs(c, 0, 0, n)
    with np.load(folder / f"extra-{c}-000.npz") as file:
        score = file["cross"]
    for p in range(2):
        history = reference(p)[1]
        for j in range(min(n, 512)):
            for flip in range(2):
                model = DDM()
                result = 0
                for pos, b in enumerate(np.r_[history, y[j] ^ flip]):
                    model.update(int(b))
                    if model.drift_detected and pos >= 256:
                        result = 976 - pos
                        break
                assert result == score[p, j, flip]
    print("Native DDM checked", c, 4 * min(n, 512), flush=True)


def warm(folder, c, blocks):
    from river.drift.binary import DDM

    results = []
    scores = []
    means = []
    for b in range(blocks):
        with np.load(folder / f"extra-{c}-{b:03d}.npz") as f:
            scores.append(f["cross"])
            means.append(f["signed"])
    cross = np.concatenate(scores, axis=1)
    for p in range(2):
        history = reference(p)[1]
        m = DDM()
        flags = []
        for i, v in enumerate(history):
            m.update(int(v))
            if m.drift_detected:
                flags.append(i + 1)
        for flip in range(2):
            s = cross[p, :, flip]
            results.append(
                {
                    "path_cohort": c,
                    "prefix": p,
                    "flip": flip,
                    "prefix_flags": str(flags),
                    "warm_threshold": m._p_min + 3 * m._s_min,
                    "n": s.size,
                    "flags": int((s > 0).sum()),
                    "first_hour": 721 - int(s.max()),
                    "earliest_count": int((s == s.max()).sum()),
                    "beyond_null": int((s > cross[p, :, 0].max()).sum()),
                }
            )
    signed = np.abs(np.concatenate(means, axis=1)[:, :, None] + np.array([0.0, 0.7, -0.7]))
    np.save(folder / f"signed-{c}.npy", signed)
    return results


def compare(job):
    folder, c, k, shock, mode, small = job
    path = folder / f"mean-{c}-{k}-{shock}-{mode}.npz"
    if path.exists():
        return
    role = 0 if mode in (0, 1) else (2 if mode == 4 else 1)
    signed = np.load(folder / f"signed-{c}.npy", mmap_mode="r")
    values = signed[role]
    a = signed[0, :, 0]
    count = len(a) if mode in (0, 1) else (199 if mode == 3 else len(a) - 1)
    ref = np.sort(a[:count])
    left = ref.searchsorted(values, side="left")
    if mode in (0, 1):
        right = ref.searchsorted(values, side="right")
        tab = np.stack([(count - right) / count, (right - left) / count], axis=-1)
    else:
        tab = np.stack([(count + 1 - left) / (count + 1), np.zeros_like(values)], axis=-1)
    # Index 4 retains the recorded MAE for actual cost of forecasts, only p is replaced.
    table = np.broadcast_to(tab[:, :, None, :], (len(a), 3, 9, 2))
    score = np.load(R / f"g-{c}-{role}.npy", mmap_mode="r")
    refit = np.load(R / f"f-{c}-{role}.npy", mmap_mode="r")
    slope, cap = schedule(k)
    output = []
    months = np.zeros(24, np.int64)
    size = 6 if small else 500
    for b in range(1 if small else 80):
        g = rng(c, 30, k, b)
        idx = g.integers(len(a), size=(size, 24 * k), dtype=np.int32)
        uni = g.random(idx.shape)
        v, m = simulate(
            k, bool(shock), idx, uni, score, refit, table, slope, cap, mode, np.array([4]), np.empty((0, 4))
        )
        output.append(v[:, 0])
        months += m[0]
    vals = np.concatenate(output)
    if mode == 3:
        assert not vals[:, 10].any()
    assert np.isclose(months.sum(), 24 * vals[:, 3].sum())
    # For a randomized rank the exact quantity is expected mass, not a count at the left endpoint.
    if mode <= 1:
        left, width = tab[:, 0, 0], tab[:, 0, 1]
        hits = np.clip((0.05 / k - left) / width, 0.0, 1.0).sum()
        assert abs(hits / len(a) - 0.05 / k) < 1e-12
    else:
        hits = int((tab[:, 0, 0] <= 0.05 / k).sum())
    save_npz(path, vals=vals, monthly=months, hits=hits, n=len(a))


def write_rows(folder, filename, rows):
    with (folder / f"{filename}.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def collect(folder, output, blocks):
    rows = []
    for c, k, shock, mode in product(range(2), (10, 100), range(2), range(5)):
        with np.load(folder / f"mean-{c}-{k}-{shock}-{mode}.npz") as f:
            vals = f["vals"]
            r = {"seed": c, "K": k, "shock": shock, "mode": MODES[mode], "rule": "Signed"}
            r.update(dict(zip(METRICS, vals.mean(0), strict=True)))
            r["any_lo"], r["any_hi"] = cp(vals[:, 0].sum(), len(vals))
            r["sup_lo"], r["sup_hi"] = eb(vals[:, 2], 1)
            r["v_lo"], r["v_hi"] = eb(vals[:, 3], k)
            r["wait_cond"] = r["wait"] / r["found"] if r["found"] else None
            r["peak_v"] = f["monthly"].max() / len(vals)
            if mode <= 1:
                r["prob_q"] = 0.05 / k
            else:
                r["prob_q"] = float(f["hits"]) / int(f["n"])
            rows.append(r)
    write_rows(output, "signed", rows)


def main(folder, small):
    n, blocks = (512, 1) if small else (2500, 200)
    folder.mkdir(exist_ok=True)
    jobs = [(folder, c, b, n) for c, b in product([0, 1], range(blocks))]
    panels = [
        (folder, c, k, shock, mode, small) for c, k, shock, mode in product(range(2), (10, 100), range(2), range(5))
    ]
    if small:
        for j in jobs:
            generate(j)
    else:
        with ProcessPoolExecutor(10) as pool:
            list(pool.map(generate, jobs))
    res = []
    for c in range(2):
        rivercheck(folder, c, n)
        res.extend(warm(folder, c, blocks))
    output = folder if small else O
    write_rows(output, "warm", res)
    if small:
        for j in panels:
            compare(j)
    else:
        with ProcessPoolExecutor(10) as pool:
            list(pool.map(compare, panels))
    collect(folder, output, blocks)
    (folder / "status.json").write_text(
        json.dumps({"state": "complete", "block_count": len(jobs), "panels": len(panels)})
    )
    print("OK", len(jobs), "parts", len(panels), "panels", flush=True)


if __name__ == "__main__":
    if "--smoke" in sys.argv:
        with tempfile.TemporaryDirectory() as t:
            main(Path(t), True)
    else:
        main(R / "controls", False)

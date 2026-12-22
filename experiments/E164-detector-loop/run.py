"""Run from code using its frozen environment. All writes stay in this experiment."""

import os

for v in ("MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ[v] = "1"
import argparse
import hashlib
import json
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path

import numpy as np
from paths import HERE, fit, generate, inputs, reference, rng, save_npz
from policy import load_grid, make_grid, panel, schedule, simulate, tables


def checks(folder, c, n):
    from river import drift
    from scipy.signal import lfilter

    from fleetcal.online import DualBudgetMonitor

    scale = fit(c)
    ref, prefix = reference(c)
    z, _ = inputs(c, 0, 9, 512)
    assert abs(z.std() - 1) < 0.04 and abs(np.corrcoef(z[:, 1:].ravel(), z[:, :-1].ravel())[0, 1] - 0.7) < 0.025
    for role in range(3):
        data, bits = inputs(c, role, 0, n)
        with np.load(folder / f"x-{c}-{role}-0000.npz") as f:
            paths, times, fits = f["score"], f["ph_time"], f["refit"]
        for k in range(min(n, 24)):
            for s, bias in enumerate([0.0, 0.7, -0.7]):
                x = data[k] + bias
                reference_path = np.abs(np.r_[ref, x])
                ph = drift.PageHinkley(mode="up")
                ad = drift.ADWIN()
                dd = drift.binary.DDM()
                a = d = p = pt = 0
                for pos, (val, y) in enumerate(zip(reference_path, np.r_[prefix, bits[k] ^ int(s > 0)], strict=True)):
                    ph.update(float(val))
                    ad.update(float(val))
                    dd.update(int(y))
                    if pos >= 256:
                        if ad.drift_detected and a == 0:
                            a = 976 - pos
                        if dd.drift_detected and d == 0:
                            d = 976 - pos
                        if ph.drift_detected:
                            p = max(p, ph._sum_increase - ph._min_increase)
                            if pt == 0:
                                pt = pos - 255
                assert (a, d, pt) == (paths[k, s, 0], paths[k, s, 7], times[k, s])
                assert p == paths[k, s, 1]

                def standard(e):
                    return (abs(e) - np.sqrt(2 / np.pi)) / np.sqrt(1 - 2 / np.pi)

                def cus(e):
                    sums = np.r_[0, np.cumsum(standard(e) - 0.25)]
                    return (sums - np.minimum.accumulate(sums)).max()

                ma = abs(x).mean()
                ew = lfilter([0.1], [1, -0.9], standard(x)).max()
                wh = cus(np.r_[x[0], (x[1:] - 0.7 * x[:-1]) / np.sqrt(0.51)])
                joint = 0
                for w, (mu, sd, sv) in zip([1, 3, 7, 14], scale, strict=True):
                    y = np.lib.stride_tricks.sliding_window_view(x.clip(-1.5, 1.5), 24 * w)[::24]
                    joint = max(joint, ((abs(y).mean(1) - mu) / sd).max(), abs(y.mean(1) / sv).max())
                np.testing.assert_allclose(paths[k, s, 2:7], [cus(x), ew, ma, joint, wh], atol=1.0e-10)
            for theta in range(2):
                response = data[k] + 0.7 * theta
                assert fits[k, 0, theta] == int(((response - 0.7) ** 2).mean() < (response**2).mean())
                assert fits[k, 1, theta] == int((bits[k] ^ theta).sum() > 360)
    grid, fits = load_grid(folder, c, 0, 1)
    tb, mass = tables(grid, grid, 0)
    for j in range(9):
        for q in [0.0005, 0.005]:
            a, b = tb[:, 0, j, 0], tb[:, 0, j, 1]
            assert abs(np.clip((q - a) / np.where(b > 0, b, 1.0), 0.0, 1.0).mean() - min(q, mass[j])) < 1.0e-12
    for k in (10, 100):
        slopes, cap = schedule(k)
        ids = rng(c, 4, k).integers(n, size=(1, 24 * k), dtype=np.int32)
        uni = rng(c, 5, k).random(ids.shape)
        names = [str(i) for i in range(k)]
        # Equality at the nominal cap is a sensitive case with binary64 rounding.
        api = DualBudgetMonitor(names, 24)
        for t in range(24):
            for d, entry in enumerate(api.close(t + 1, dict.fromkeys(names, 0.0))):
                assert slopes[t * k + d, min(t * k + d, slopes.shape[1] - 1)] == entry.level
        assert entry.level == cap and entry.level <= 0.05 / k
        for j in range(9):
            trace = np.empty((k * 24, 4))
            v, m = simulate(k, True, ids, uni, grid, fits, tb, slopes, cap, 0, np.array([j]), trace)
            mon = DualBudgetMonitor(names, 24)
            for i, window in enumerate(trace.reshape(24, k, 4)):
                dec = mon.close(i + 1, dict(zip(names, window[:, 0], strict=True)))
                assert np.array_equal([el.alert for el in dec], window[:, 2])
                np.testing.assert_array_equal([el.level for el in dec], window[:, 1])
            false = (trace[:, 2] * (1 - trace[:, 3])).cumsum()
            assert (
                m.sum() == false[-1] and abs(v[0, 0, 2] - (false / np.maximum(1, trace[:, 2].cumsum())).max()) < 1.0e-12
            )
    print("River, generator, scores, ranks, fitted models, sequential monitor OK", c, flush=True)


def lock():
    return {
        f.name: hashlib.sha256(f.read_bytes()).hexdigest()
        for f in [*(HERE / s for s in ("paths.py", "policy.py", "run.py")), HERE.parents[1] / "fleetcal/online.py"]
    }


def main(folder, workers, small):
    t = time.perf_counter()
    folder.mkdir(exist_ok=True, parents=True)
    tag = folder / "inputs.json"
    if tag.exists():
        assert json.loads(tag.read_text()) == lock()
    else:
        tag.write_text(json.dumps(lock(), indent=2))
    n, blocks, size, chunks = (240, 1, 5, 1) if small else (2500, 200, 500, 80)
    for c in range(2):
        save_npz(folder / f"scale{c}.npz", scale=fit(c))
    path_jobs = [(folder, c, r, b, n) for b, c, r in product(range(blocks), range(2), range(3))]
    loop_jobs = [
        (folder, c, k, b, size, shock, mode)
        for b, c, k, shock, mode in product(range(chunks), range(2), (10, 100), (False, True), range(8))
    ]

    def status(phase, done, total):
        info = {
            "state": phase,
            "completed": done,
            "total": total,
            "elapsed": round(time.perf_counter() - t, 2),
            "workers": workers,
        }
        print(info, flush=True)
        tmp = folder / "status.tmp"
        tmp.write_text(json.dumps(info))
        os.replace(tmp, folder / "status.json")

    status("paths", 0, len(path_jobs))
    if small:
        for j in path_jobs:
            generate(j)
        for c in range(2):
            checks(folder, c, n)
    else:
        with ProcessPoolExecutor(workers) as pool:
            for i, _ in enumerate(pool.map(generate, path_jobs), 1):
                if i % 24 == 0:
                    status("paths", i, len(path_jobs))
    for c in range(2):
        make_grid(folder, c, blocks)
    if small:
        for j in loop_jobs:
            panel(j)
        for p in folder.glob("p-*.npz"):
            with np.load(p) as arr:
                v, m = arr["vals"], arr["monthly"]
                assert np.isfinite(v).all() and np.allclose(m.sum(1), v[:, :, 3].sum(0) * 24)
                if p.stem.split("-")[4] == "3":
                    assert not v[:, :, 10].any()
        print("Three regimes, two cohorts, 64 panel combinations OK")
    else:
        status("panels", 0, len(loop_jobs))
        with ProcessPoolExecutor(workers) as pool:
            for i, _ in enumerate(pool.map(panel, loop_jobs), 1):
                if i % 128 == 0:
                    status("panels", i, len(loop_jobs))
    status("complete", len(loop_jobs), len(loop_jobs))


if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("--workers", type=int, default=14)
    args.add_argument("--smoke", action="store_true")
    cfg = args.parse_args()
    if cfg.smoke:
        with tempfile.TemporaryDirectory() as d:
            main(Path(d), 1, True)
    else:
        main(HERE / "results" / "api", cfg.workers, False)

"""Reproduce the experiment, or audit the supplied small tables without raw data."""

import argparse
import csv
import hashlib
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from paths import rng
from policy import schedule

from fleetcal.online import DualBudgetMonitor

HERE = Path(__file__).resolve().parent
R = HERE / "results/api"
O = HERE / "report"


def rows(name):
    with (O / (name + ".csv")).open(encoding="utf-8-sig") as src:
        return list(csv.DictReader(src))


def audit_tables():
    data = rows("panels")
    assert len(data) == 416 and len(rows("monthly")) == 416 and len(rows("paired")) == 980
    assert len(rows("warm")) == 8 and len(rows("signed")) == 40 and len(rows("audit")) == 144
    expected = [79, 74, 71, 105]
    subset = [d for d in data if d["primary_hi"]]
    assert [round(float(d["timely"]) * 400000) for d in subset] == expected
    for d in subset:
        assert np.isclose(float(d["primary_hi"]), float(d["timely"]) + math.sqrt(math.log(160) / 80000))
        assert float(d["primary_hi"]) < 0.00823
    for d in data:
        if d["mode"] == "short":
            assert float(d["fits"]) == 0
        if d["mode"] == "exact" and d["shock"] == "0":
            k = int(d["K"])
            levels, _ = schedule(k)
            assert abs(float(d["exact_first"]) - (1 - np.prod(1 - levels[:, 0]))) < 1.0e-12
        if d["shock"] == "1":
            assert np.isclose(float(d["restricted"]), float(d["wait"]) + 540 * (1 - float(d["found"])))
        assert np.isclose(
            float(d["cost"]),
            5 * 24 * float(d["v"]) / int(d["K"]) + float(d["closed"]) + 720 * float(d["bad"]) + 30 * float(d["fits"]),
        )
    print("Tables OK. Timely counts", expected)
    manifest = HERE / "release.sha256"
    if manifest.exists():
        for line in manifest.read_text(encoding="utf8").splitlines():
            assert hashlib.sha256((HERE / line[66:]).read_bytes()).hexdigest() == line[:64], line
        print("Release hashes OK")


def replay():
    comparisons = 0
    boundary = 0
    for k in (10, 100):
        names = list(map(str, range(k)))
        levels, _ = schedule(k)
        for c, mode, shock in [(0, 0, 1), (1, 4, 0), (1, 2, 1)]:
            role = 0 if mode == 0 else (2 if mode == 4 else 1)
            tab = np.load(R / f"t-{c}-{mode}.npy", mmap_mode="r")
            refit = np.load(R / f"f-{c}-{role}.npy", mmap_mode="r")
            g = rng(c, 30, k, 0)
            ids = g.integers(len(tab), size=(500, k * 24), dtype=np.int32)[0]
            uniform = g.random((500, k * 24))[0]
            with np.load(R / f"p-{c}-{k}-{shock}-{mode}-000.npz") as f:
                want = f["vals"][0]
            for j in [0, 1, 2, 4, 5, 7, 8]:
                mon = DualBudgetMonitor(names, 24)
                fit = np.zeros(k, int)
                v = r = 0
                sup = 0.0
                for t in range(24):
                    sl = slice(t * k, t * k + k)
                    true = ((np.arange(k) < k // 10) & bool(shock) & (t >= 6)).astype(int)
                    wrong = true != fit
                    state = (true - fit) % 3
                    a = tab[ids[sl], state, j]
                    p = a[:, 0] + uniform[sl] * a[:, 1]
                    for i, decision in enumerate(mon.close(t + 1, dict(zip(names, p, strict=True)))):
                        level = levels[t * k + i, min(r, levels.shape[1] - 1)]
                        assert level == decision.level and decision.alert == (p[i] <= level)
                        comparisons += 1
                        if p[i] == 0.05 / k and decision.level < 0.05 / k:
                            assert not decision.alert
                            boundary += 1
                        if decision.alert:
                            r += 1
                            v += int(not wrong[i])
                            fit[i] = refit[ids[t * k + i], int(j >= 7), true[i]]
                            sup = max(sup, v / r)
                np.testing.assert_allclose(want[j, [1, 2, 3, 10]], [v / max(1, r), sup, v / 24, r / k], atol=1.0e-14)
    assert boundary > 0
    print("Direct package replay", comparisons, "tests and", boundary, "nominal ties")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable Python assertions")
    cli = argparse.ArgumentParser()
    cli.add_argument("--workers", type=int, default=14)
    cli.add_argument("--check", action="store_true", help="Validate reported values only")
    cli.add_argument("--replay", action="store_true", help="Use existing calculation blocks")
    arg = cli.parse_args()
    if not arg.check:
        steps = (
            [("summarize.py",)]
            if arg.replay
            else [
                ("run.py", "--smoke"),
                ("run.py", "--workers", str(arg.workers)),
                ("diagnose.py", "--smoke"),
                ("diagnose.py",),
                ("summarize.py",),
            ]
        )
        for file, *options in steps:
            subprocess.run(
                [sys.executable, "-B", "-X", "utf8", str(HERE / file), *options], cwd=HERE.parents[1], check=True
            )
        replay()
    audit_tables()

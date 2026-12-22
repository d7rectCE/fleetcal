"""Reproduce E272. Keep every same-tick OR event, including non-record scores."""

import argparse
import hashlib
import io
import json
import os
import runpy
import sys
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from pathlib import Path

for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ[var] = "1"

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
sys.path.insert(0, str(CODE))
import numpy as np
from scipy.stats import beta

from fleetcal.native import _flag_events
from fleetcal.verify_flags import FlagCalibration

GEN = CODE / "experiments/E212-native-rate/run.py"
generate = runpy.run_path(str(GEN))["generate"]
METHODS = ("adwin", "ddm", "ph")
COHORTS = ("bank", "null", "step25", "step45", "ramp45")
DT = np.dtype([("path", "<i4"), ("tick", "<i2"), ("mask", "u1"), ("score", "<f8")])
LEVEL = Fraction(1, 80)


def part(args):
    seed, group, k, n = args
    bits = generate(seed, group, k, n)
    events = []
    high = []
    for i, word in enumerate(bits.tolist()):
        merged = {}
        for d, name in enumerate(METHODS):
            for tick, s in _flag_events(word, name):
                mask, old = merged.get(tick, (0, s))
                assert old == s and not mask & (1 << d)
                merged[tick] = (mask | (1 << d), s)
        high.append(max((s for _, s in merged.values()), default=-np.inf))
        events.extend((k * 1000 + i, t, *merged[t]) for t in sorted(merged))
    return np.array(events, dtype=DT), np.array(high), hashlib.sha256(bits.tobytes()).hexdigest()


def cp(k, n, tail=0.025):
    return [float(beta.ppf(tail, k, n - k + 1)) if k else 0.0, float(beta.isf(tail, k + 1, n - k)) if k < n else 1.0]


def ratio(a, b):
    return a / b if b else None


def analyze(log, high, bank, group):
    modes = {
        "iid_fixed": FlagCalibration(bank, horizon=720, addresses=100, basis="iid_fixed", failure=LEVEL),
        "exchangeable": FlagCalibration(bank, horizon=720, addresses=100, basis="exchangeable"),
    }
    n = len(high)
    size = len(bank)
    idx = log["path"]
    tick = log["tick"]
    valid = tick > 240 if group != "null" else np.ones(len(log), bool)
    ordered = np.sort([v if v is not None else -np.inf for v in bank])
    ranks = 1 + size - np.searchsorted(ordered, log["score"], side="left")
    raw = np.full(n, 721)
    np.minimum.at(raw, idx[valid], tick[valid])
    eligible = raw <= 720
    opportunities = int(eligible.sum())
    report = {"paths": n, "or_ticks": len(log), "target_ticks": int(valid.sum()), "opportunities": opportunities}
    trace = np.empty(len(log), dtype=DT.descr + [("rank", "<i4"), ("passed", "u1"), ("issued", "u1")])
    for key in DT.names:
        trace[key] = log[key]
    trace["rank"] = ranks
    trace["passed"] = 0
    trace["issued"] = 0
    names = {m: [d for j, d in enumerate(METHODS) if m & (1 << j)] for m in range(1, 8)}
    for bit, (name, c) in enumerate(modes.items()):
        passed = ranks <= c.cutoff
        first = np.full(n, 721)
        np.minimum.at(first, idx[passed], tick[passed])
        issued = passed & (tick == first[idx])
        # The maximum over all scores is a second, offline check on first decisions.
        maximum_ranks = 1 + size - np.searchsorted(ordered, high, side="left")
        assert np.array_equal(first <= 720, maximum_ranks <= c.cutoff)
        assert issued.sum() == (first <= 720).sum()
        previous = -1
        for i, (path, t, mask, s) in enumerate(log.tolist()):
            if path != previous:
                assert path > previous
                monitor = c.start()
                previous = path
            row = monitor.update(t, names[mask], s)
            assert row["rank"] == ranks[i] and row["passes"] == passed[i] and row["alert"] == issued[i]
            assert Fraction(*row["p_period"]) == Fraction(int(ranks[i]), size + 1)
            assert Fraction(*row["p_fleet"]) == min(1, Fraction(100 * int(ranks[i]), size + 1))
        trace["passed"] |= passed.astype("u1") << bit
        trace["issued"] |= issued.astype("u1") << bit
        good = (first <= 720) & eligible
        if group != "null":
            good &= first > 240
        k = int(good.sum())
        count = int(issued.sum())
        after = int((passed & valid).sum())
        delays = first[good] - raw[good]
        assert not len(delays) or min(delays) >= 0
        result = {
            "cutoff": c.cutoff,
            "passed": int(passed.sum()),
            "issued": count,
            "duplicates": int(passed.sum()) - count,
            "target_passed": after,
            "tick_retention": ratio(after, int(valid.sum())),
            "detectors": {},
        }
        for j, d in enumerate(METHODS):
            has = valid & ((log["mask"] & (1 << j)) != 0)
            result["detectors"][d] = {
                "ticks": int(has.sum()),
                "passed": int((has & passed).sum()),
                "issued": int((has & issued).sum()),
            }
        if group == "null":
            result.update(
                ev=100 * count / n,
                ev_ci95=[100 * x for x in cp(count, n)],
                reduction=1 - after / len(log) if len(log) else None,
            )
        else:
            result.update(
                retained=k,
                lost=opportunities - k,
                early=count - k,
                early_lost=int((eligible & (first <= 240)).sum()),
                no_post_flag=n - opportunities,
                retention=ratio(k, opportunities),
                retention_lower=cp(k, opportunities, float(LEVEL))[0] if opportunities else None,
                median_extra=float(np.median(delays)) if k else None,
                immediate=int((delays == 0).sum()),
            )
        report[name] = result
    return report, trace


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def execute(pilot, verify):
    output = HERE / "results"
    if pilot:
        output = output / "pilot"
    if not verify:
        output.mkdir(parents=True, exist_ok=True)
    hashes = {}

    def save(name, data):
        dest = output / name
        if isinstance(data, np.ndarray):
            fd = io.BytesIO()
            np.save(fd, data, allow_pickle=False)
            raw = fd.getvalue()
        else:
            raw = (json.dumps(data, sort_keys=True, allow_nan=False, indent=2) + "\n").encode()
        if verify or dest.exists():
            if raw != dest.read_bytes():
                raise ValueError(f"{name} mismatch")
        else:
            with dest.open("xb") as file:
                file.write(raw)
        hashes[name] = sha(dest)

    totals = {}
    with ProcessPoolExecutor(max_workers=2 if pilot else 6) as pool:
        for seed in (27200,) if pilot else (27201, 27202):
            reports = {}
            for group, n in zip(COHORTS, (64,) * 5 if pilot else (20000, 40000, 4000, 4000, 4000), strict=True):
                jobs = [(seed, group, i // 1000, min(n - i, 1000)) for i in range(0, n, 1000)]
                parts = list(pool.map(part, jobs))
                log = np.concatenate([x[0] for x in parts])
                high = np.concatenate([x[1] for x in parts])
                assert len(high) == n
                if group == "bank":
                    bank = [float(x) if np.isfinite(x) else None for x in high]
                    save(f"{seed}-maxima.npy", high)
                    reports[group] = {"paths": n, "silent": bank.count(None)}
                else:
                    reports[group], log = analyze(log, high, bank, group)
                reports[group]["input_sha256"] = [x[2] for x in parts]
                save(f"{seed}-{group}.npy", log)
                print(seed, group, n, len(log), flush=True)
            red = reports["null"]["iid_fixed"]["reduction"]
            low = reports["step45"]["iid_fixed"]["retention_lower"]
            reports["criterion"] = None if pilot or red is None or low is None else red >= 0.90 and low >= 0.80
            totals[seed] = reports
    save("summary.json", totals)
    sources = [Path(__file__), GEN, CODE / "fleetcal/native.py", CODE / "fleetcal/verify_flags.py"]
    protocol = (HERE / "README.md").read_bytes().partition("## Итог".encode())[0]
    save(
        "manifest.json",
        {
            "sources": {x.relative_to(CODE).as_posix(): sha(x) for x in sources},
            "protocol": hashlib.sha256(protocol).hexdigest(),
            "outputs": hashes.copy(),
        },
    )
    print({k: v["criterion"] for k, v in totals.items()})


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    args = cli.add_mutually_exclusive_group(required=True)
    for option in ("pilot", "run", "verify"):
        args.add_argument("--" + option, action="store_true")
    mode = cli.parse_args()
    if __debug__ is False:
        raise ValueError("assertions required")
    if mode.pilot or mode.verify:
        execute(True, mode.verify)
    if mode.run or mode.verify:
        if not (HERE / "results/pilot/manifest.json").is_file():
            raise ValueError("run --pilot first")
        execute(False, mode.verify)

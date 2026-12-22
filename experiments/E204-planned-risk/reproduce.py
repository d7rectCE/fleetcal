"""Reproduce E204 on new synthetic paths, or verify its frozen artifacts."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import platform
import runpy
import sys
from pathlib import Path

import matplotlib
import numba
import numpy as np
import river
import scipy
from numba import njit
from river import drift

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from report_e204 import TAIL, make_report, summarize

from fleetcal.planned import DEFAULT_P0, DEFAULT_P1, TARGET_LENGTHS, PlannedRiskMonitor
from fleetcal.risk import RiskMonitor

H = 720
STEP = 24
Q = 0.0005
QUOTAS = (Q, 0.05)
SEEDS = (204016, 204116)
CASES = (
    ("iid15", 0, 0.15),
    ("iid35", 0, 0.35),
    ("dependent", 0, 0.15),
    ("p20-t145", 145, 0.20),
    ("p25-t145", 145, 0.25),
    ("p30-t145", 145, 0.30),
    ("p45-t145", 145, 0.45),
    ("p25-t212", 212, 0.25),
)
MODES = ("scan", "PH+0", "PH+96")
METHODS = tuple(f"{family} {mode} {q:g}" for q in QUOTAS for family in ("E200", "E204") for mode in MODES) + (
    "PH raw",
    "mean",
    "fixed",
    "split",
)
RESULTS = HERE / "results"
REPORT = HERE / "report"
E200_SCRIPT = HERE.parent / "E200-immediate-risk" / "reproduce.py"
e200 = runpy.run_path(str(E200_SCRIPT))
ph_flags = e200["ph_flags"]


@njit
def generate(uniforms, scenario, onset, rate):
    bits = np.empty(uniforms.shape, np.uint8)
    for i in range(len(uniforms)):
        for t in range(2 * H):
            prob = 0.35 if scenario == 1 else 0.15
            if scenario == 2:
                if t < H:
                    prior = bits[i, t - t % 2 - 1] if t >= 2 else 0
                    prob = 0.10 if prior == t % 2 else 0.20
                else:
                    prob = 0.08
                    for j in range(max(H, t - 8), t):
                        if bits[i, j]:
                            prob = 0.15
                            break
            elif onset and t >= H + onset - 1:
                prob = rate
            bits[i, t] = uniforms[i, t] < prob
    return bits


def draw(seed, scenario, count):
    _, onset, rate = CASES[scenario]
    rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([seed, scenario])))
    for start in range(0, count, 1000):
        yield generate(rng.random((min(1000, count - start), 2 * H)), scenario, onset, rate)


def tables():
    original = e200["tables"](0)
    planned = PlannedRiskMonitor({"x": np.zeros(H)}, horizon=H, stride=STEP)
    new = [
        e200["boundaries"](
            np.log1p(-planned._a),
            np.log1p(planned._b),
            planned._bounds,
            math.log((H // STEP) * len(planned._a) / quota),
        )
        for quota in QUOTAS
    ]
    return np.stack((original[0], new[0], original[1], new[1]))


@njit
def first_releases(paths, thresholds):
    times = np.zeros((len(paths), 16), np.int16)
    prefix = np.zeros(H + 1, np.int32)
    for i in range(len(paths)):
        y = paths[i, H:]
        flags = ph_flags(y)
        r = int(paths[i, :H].sum())
        last = 0
        upper = r / H + math.sqrt(math.log(2 / Q) / (2 * H))
        for t in range(1, H + 1):
            prefix[t] = prefix[t - 1] + y[t - 1]
            flag = flags[t - 1]
            if flag:
                last = t
                if not times[i, 12]:
                    times[i, 12] = t
            active = last > 0 and t - last <= 96
            for group in range(len(thresholds)):
                scan = group * 3
                immediate = scan + 1
                follow = scan + 2
                end = 0
                if not times[i, scan] or (flag and not times[i, immediate]):
                    end = t
                elif active and not times[i, follow]:
                    end = last
                for s in range(0, end, STEP):
                    if prefix[t] - prefix[s] < thresholds[group, r, t - s]:
                        continue
                    if not times[i, scan]:
                        times[i, scan] = t
                    if flag and not times[i, immediate]:
                        times[i, immediate] = t
                    if active and s < last and not times[i, follow]:
                        times[i, follow] = t
                    # The next start cannot be earlier than this one.
                    break
            k = prefix[t]
            if not times[i, 13] and k / t - r / H >= math.sqrt(0.5 * (1 / H + 1 / t) * math.log(H / Q)):
                times[i, 13] = t
            if not times[i, 14] and k * math.log(3 - 2 * 0.15) + (t - k) * math.log(1 - 2 * 0.15) >= math.log(1 / Q):
                times[i, 14] = t
            if not times[i, 15] and k * math.log(3) - t * math.log1p(2 * upper) >= math.log(2 / Q):
                times[i, 15] = t
    return times


def check_path(path, thresholds, times):
    y = path[H:]
    detector = drift.PageHinkley(mode="up", threshold=8, delta=0.01)
    flags = []
    for bit in y:
        detector.update(int(bit))
        flags.append(detector.drift_detected)
    np.testing.assert_array_equal(flags, ph_flags(y))
    legacy = e200["first_release"](path[None], thresholds[0], thresholds[2], 0, False)[0]
    np.testing.assert_array_equal(times[[1, 2, 0, 6, 12, 13, 14, 15]], legacy[:8])
    r = int(path[:H].sum())
    prefix = np.r_[0, np.cumsum(y, dtype=np.int32)]
    for group, cut in enumerate(thresholds):
        q = QUOTAS[group // 2]
        cls = RiskMonitor if group % 2 == 0 else PlannedRiskMonitor
        for index, (mode, delay) in enumerate((("standalone", 0), ("flags", 0), ("flags", 96))):
            monitor = cls({"x": path[:H]}, mode=mode, followup=delay, alpha=q, horizon=H, stride=STEP)
            releases = []
            for t, (bit, flag) in enumerate(zip(y, flags, strict=True), 1):
                row = monitor.update("x", bit, tick=t, flag=flag)
                latest = row.last_flag if mode == "flags" and row.eligible else t
                starts = np.arange(0, latest, STEP)
                crossing = bool(np.any(prefix[t] - prefix[starts] >= cut[r, t - starts]))
                if crossing != (row.p_value <= q):
                    raise AssertionError((group, index, "crossing", t, row))
                if row.start - 1 not in starts:
                    raise AssertionError((group, index, "start", row))
                if row.alert:
                    releases.append(t)
            expected = int(times[group * 3 + index])
            if releases != ([expected] if expected else []):
                raise AssertionError((group, index, "release", releases, expected))


def check_generator():
    u = np.full((1, 2 * H), 0.16)
    for z, (_, onset, rate) in enumerate(CASES):
        if z == 2:
            continue
        expected = np.full(2 * H, z == 1)
        if onset:
            expected[H + onset - 1 :] = True
        np.testing.assert_array_equal(generate(u, z, onset, rate)[0], expected)
    u[:] = 0.14
    u[0, H] = 0
    u[0, H + 1 : H + 8] = 0.3
    bits = generate(u, 2, 0, 0.15)[0]
    np.testing.assert_array_equal(bits[:6], [0, 1, 1, 0, 0, 1])
    np.testing.assert_array_equal(bits[H : H + 10], [1, 0, 0, 0, 0, 0, 0, 0, 1, 1])
    u[0, H + 8] = 0.20
    assert generate(u, 2, 0, 0.15)[0, H + 9] == 0


def check_array(times, count):
    if times.shape != (count, len(METHODS)) or times.dtype != np.int16 or np.any((times < 0) | (times > H)):
        raise ValueError("invalid first release array")
    # A gate can only remove eligible looks. The smaller quota does likewise.
    ordered = np.where(times > 0, times, H + 1)
    for base in (0, 3, 6, 9):
        if not np.all((ordered[:, base] <= ordered[:, base + 2]) & (ordered[:, base + 2] <= ordered[:, base + 1])):
            raise ValueError("gated release precedes a superset")
    if not np.all(ordered[:, :6] >= ordered[:, 6:12]):
        raise ValueError("rare release precedes the larger quota")


def count_for(onset):
    return 4000 if onset else 40000


def digest(path):
    data = path.read_bytes()
    if path.suffix in (".md", ".py"):
        data = data.replace(b"\r\n", b"\n")
    if path == HERE / "README.md":
        data = data.split("\n## Итог ·".encode())[0].rstrip()
    return hashlib.sha256(data).hexdigest()


def json_bytes(content):
    return (json.dumps(content, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def save_once(path, data):
    if path.exists() and path.read_bytes() != data:
        raise ValueError(f"{path} differs from stored result")
    if not path.exists():
        temporary = path.with_suffix(path.suffix + ".tmp")
        temporary.write_bytes(data)
        temporary.replace(path)


def save_array(path, data):
    if path.exists():
        np.testing.assert_array_equal(np.load(path, allow_pickle=False), data)
        return
    temporary = path.with_suffix(".tmp")
    with temporary.open("wb") as stream:
        np.save(stream, data, allow_pickle=False)
    temporary.replace(path)


def manifest(bits):
    sources = (
        HERE / "README.md",
        HERE / "reproduce.py",
        HERE / "report_e204.py",
        E200_SCRIPT,
        ROOT / "fleetcal/planned.py",
        ROOT / "fleetcal/risk.py",
        ROOT / "tests/test_planned.py",
    )
    artifacts = sorted(RESULTS.glob("*.npy")) + [RESULTS / "summary.json", REPORT / "REPORT.md", REPORT / "power.png"]
    source_hashes = {p.relative_to(ROOT).as_posix(): digest(p) for p in sources}
    old_status = json.loads((E200_SCRIPT.parent / "results/status.json").read_text(encoding="utf-8"))
    for source in ("fleetcal/risk.py", E200_SCRIPT.relative_to(ROOT).as_posix()):
        if source_hashes[source] != old_status["inputs"][source]:
            raise ValueError(f"E200 source no longer matches its frozen hash: {source}")
    return {
        "state": "complete",
        "versions": {
            "python": platform.python_version(),
            **{module.__name__: module.__version__ for module in (np, numba, river, scipy, matplotlib)},
        },
        "inputs": source_hashes,
        "artifacts": {p.relative_to(HERE).as_posix(): digest(p) for p in artifacts},
        "bit_sha256_c_order_uint8_rows_reference_then_live": bits,
        "columns": METHODS,
        "no_release": 0,
        "seeds": SEEDS,
        "cases_index_order": CASES,
        "planned": {"p0": DEFAULT_P0, "p1": DEFAULT_P1, "n_star": TARGET_LENGTHS},
        "horizon": H,
        "reference_length": H,
        "stride": STEP,
        "quotas": QUOTAS,
        "joint_tail": TAIL,
    }


def run(smoke):
    check_generator()
    thresholds = tables()
    stress = np.r_[np.zeros(H, dtype=np.uint8), np.tile(np.r_[np.zeros(60), np.ones(60)], 6)].astype(np.uint8)
    stress_times = first_releases(stress[None], thresholds)[0]
    assert ph_flags(stress[H:]).sum() >= 2 and np.all(stress_times[:12] > 0)
    check_path(stress, thresholds, stress_times)
    summary, inputs = {}, {}
    if not smoke:
        RESULTS.mkdir(exist_ok=True)
    for seed in SEEDS[:1] if smoke else SEEDS:
        summary[str(seed)] = {}
        for scenario in (0, 2, 6) if smoke else range(len(CASES)):
            case, onset, _ = CASES[scenario]
            name = f"{seed}-{case}.npy"
            bit_hash = hashlib.sha256()
            blocks = []
            count = 6 if smoke else count_for(onset)
            for paths in draw(seed, scenario, count):
                bit_hash.update(paths.tobytes())
                times = first_releases(paths, thresholds)
                if not blocks:
                    check_path(paths[0], thresholds, times[0])
                blocks.append(times)
            times = np.concatenate(blocks)
            check_array(times, count)
            summary[str(seed)][case] = summarize(times, onset, H, METHODS, MODES)
            inputs[name] = bit_hash.hexdigest()
            if not smoke:
                save_array(RESULTS / name, times)
            print(f"{seed} {case} {count} paths, full-path API check passed", flush=True)
    if smoke:
        return
    save_once(RESULTS / "summary.json", json_bytes(summary))
    make_report(REPORT, summary, SEEDS, CASES, METHODS, MODES, Q)
    save_once(RESULTS / "status.json", json_bytes(manifest(inputs)))


def verify():
    status = json.loads((RESULTS / "status.json").read_text(encoding="utf-8"))
    summary, inputs = {}, {}
    expected_names = {f"{seed}-{case}.npy" for seed in SEEDS for case, _, _ in CASES}
    if {p.name for p in RESULTS.glob("*.npy")} != expected_names:
        raise ValueError("unexpected set of primary arrays")
    for seed in SEEDS:
        summary[str(seed)] = {}
        for index, (case, onset, _) in enumerate(CASES):
            name = f"{seed}-{case}.npy"
            count = count_for(onset)
            times = np.load(RESULTS / name, allow_pickle=False)
            check_array(times, count)
            summary[str(seed)][case] = summarize(times, onset, H, METHODS, MODES)
            bit_hash = hashlib.sha256()
            for paths in draw(seed, index, count):
                bit_hash.update(paths.tobytes())
            inputs[name] = bit_hash.hexdigest()
    if json_bytes(summary) != (RESULTS / "summary.json").read_bytes():
        raise ValueError("summary does not match the primary arrays")
    if json_bytes(status) != json_bytes(manifest(inputs)):
        raise ValueError("manifest, source, primary data or report hash differs")
    print(f"Verified sources, bit streams, {len(expected_names)} paired arrays, summary, report and plot.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--smoke", action="store_true")
    mode.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    if args.verify:
        verify()
    else:
        run(args.smoke)

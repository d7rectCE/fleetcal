"""Reproduce the E208 paired-control simulation with bounded batch memory."""

from __future__ import annotations

import argparse
import ast
import hashlib
import io
import json
import os
import platform
import sys
from pathlib import Path

sys.dont_write_bytecode = True
for variable in ("NUMBA_NUM_THREADS", "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import matplotlib
import numba
import numpy as np
import river
import scipy
from numba import njit
from reporting import make_figure, make_report
from river.drift import PageHinkley
from scipy.stats import beta

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from fleetcal.paired import FRACTIONS, WEIGHTS, PairedMonitor

H = 720
STEP = 24
START = 145
ALPHA = 0.05
K = 100
Q = ALPHA / K
TARGET = 0.8
TAIL = ALPHA / 18
FOLLOWUP = 192
SEEDS = (208016, 208116)
BATCH = 2048
HORIZONS = (96, 192, 576)
CASES = (
    (0, "near", 0.01, 0.0, None),
    (1, "noisy", 0.12, 0.0, None),
    (2, "dependent", 0.04, 0.0, None),
    (3, "identical", 0.0, 0.10, 192),
    (4, "two_pct", 0.01, 0.10, 192),
    (6, "small", 0.0, 0.05, 576),
)
METHODS = ("standalone", "PH+192")
ADDRESSES = tuple(f"model-{index}" for index in range(K))
E206 = HERE.parent / "E206-paired-control"
RESULTS = HERE / "results"


@njit
def generate(uniforms, dependent, discordance, effect):
    working = np.empty(uniforms.shape, dtype=np.int8)
    control = np.empty_like(working)
    for path in range(len(uniforms)):
        previous = 0
        for index in range(H):
            risk = 0.15
            d = discordance
            if dependent:
                risk = 0.55 if previous else 0.12
                d = 0.15 if previous else 0.04
            gap = effect if index >= START - 1 else 0.0
            x = uniforms[path, index]
            end = risk + d + gap
            working[path, index] = d <= x < end
            control[path, index] = x < d or 2 * d + gap <= x < end
            previous = working[path, index]
    return working, control


def make_thresholds():
    counts = np.arange(H + 1)
    positive = counts[None, :]
    negative = counts[:, None]
    stakes = np.array(FRACTIONS)
    wealth = np.logaddexp.reduce(
        positive[..., None] * np.log1p(stakes) + negative[..., None] * np.log1p(-stakes) + np.log(WEIGHTS),
        axis=2,
    )
    weights = (0.5 + 0.5 / (H // STEP), 0.5 / (H // STEP))
    tables = []
    min_margin = np.inf
    feasible = positive + negative <= H
    for weight in weights:
        log_distance = wealth + np.log(weight) + np.log(Q)
        tables.append(np.sum(log_distance < 0, axis=1).astype(np.int32))
        min_margin = min(min_margin, float(np.min(np.abs(log_distance[feasible]))))
    if min_margin <= 1e-8:
        raise AssertionError("Threshold too close to floating-point rounding margin")
    return np.stack(tables), min_margin


@njit
def first_standalone(diff, thresholds):
    plus_at_start = np.empty(H // STEP, dtype=np.int32)
    minus_at_start = np.empty_like(plus_at_start)
    plus = 0
    minus = 0
    for index in range(H):
        latest = index // STEP
        if index % STEP == 0:
            plus_at_start[latest] = plus
            minus_at_start[latest] = minus
        value = diff[index]
        if value <= 0:
            minus += int(value == -1)
            continue
        plus += 1
        for start in range(latest + 1):
            if plus - plus_at_start[start] >= thresholds[int(start > 0), minus - minus_at_start[start]]:
                return index + 1
    return 0


@njit
def ph_flags(y):
    """River PageHinkley in up mode with the fixed E206 settings."""
    flags = np.zeros(H, dtype=np.bool_)
    count = 0
    mean = 0.0
    cumulative = 0.0
    minimum = np.inf
    for index in range(H):
        count += 1
        mean += (y[index] - mean) / count
        cumulative = 0.9999 * cumulative + (y[index] - mean) - 0.01
        minimum = min(minimum, cumulative)
        if count >= 30 and cumulative - minimum > 8:
            flags[index] = True
            count = 0
            mean = 0.0
            cumulative = 0.0
            minimum = np.inf
    return flags


@njit
def first_after_flag(diff, flags, thresholds, standalone):
    if standalone == 0:
        return 0
    plus_at_start = np.empty(H // STEP, dtype=np.int32)
    minus_at_start = np.empty_like(plus_at_start)
    plus = 0
    minus = 0
    last_flag = -H
    for index in range(H):
        if index % STEP == 0:
            plus_at_start[index // STEP] = plus
            minus_at_start[index // STEP] = minus
        value = diff[index]
        plus += int(value == 1)
        minus += int(value == -1)
        if flags[index]:
            last_flag = index
        if index + 1 < standalone or index - last_flag > FOLLOWUP:
            continue
        if value <= 0 and not flags[index]:
            continue
        for start in range(last_flag // STEP + 1):
            if plus - plus_at_start[start] >= thresholds[int(start > 0), minus - minus_at_start[start]]:
                return index + 1
    return 0


@njit
def first_releases(working, controls, thresholds, alternative):
    out = np.zeros((len(working), 2 if alternative else 1), dtype=np.int16)
    for index in range(len(working)):
        diff = working[index] - controls[index]
        standalone = first_standalone(diff, thresholds)
        out[index, 0] = standalone
        if alternative and standalone:
            out[index, 1] = first_after_flag(diff, ph_flags(working[index]), thresholds, standalone)
    return out


def check_generator():
    # Execute just E206's generator on the same monitored uniforms, without loading its driver.
    source = ast.parse((E206 / "reproduce.py").read_text(encoding="utf-8"))
    old_generate = next(node for node in source.body if isinstance(node, ast.FunctionDef) and node.name == "generate")
    old_generate.decorator_list.clear()
    reference = {"np": np, "H": H}
    exec(compile(ast.Module(body=[old_generate], type_ignores=[]), "E206 generate", "exec"), reference)  # noqa: S102
    uniforms = np.random.Generator(np.random.PCG64(208)).random((4, H))
    uniforms[0, :4] = [0.039, 0.060, 0.14, 0.60]
    uniforms[0, START - 2 : START + 2] = [0.105, 0.105, 0.215, 0.285]
    old_uniforms = np.concatenate((np.full_like(uniforms, 0.5), uniforms), axis=1)
    for index, name, d, effect, _ in CASES:
        y, c = generate(uniforms, name == "dependent", d, effect)
        old_y, old_c = reference["generate"](old_uniforms, index, d, effect)
        np.testing.assert_array_equal(y, old_y[:, H:])
        np.testing.assert_array_equal(c, old_c)
    y, c = generate(uniforms, True, 0.04, 0)
    np.testing.assert_array_equal(y[0, :4], [0, 1, 0, 0])
    np.testing.assert_array_equal(c[0, :4], [1, 0, 1, 0])
    y, c = generate(uniforms, False, 0.01, 0.10)
    np.testing.assert_array_equal(y[0, START - 2 : START + 2], [1, 1, 1, 0])
    np.testing.assert_array_equal(c[0, START - 2 : START + 2], [1, 0, 1, 0])


def check_path(y, c, thresholds, expected, custom_flags=None):
    diff = y - c
    flags = np.zeros(H, dtype=bool)
    if len(expected) == 2:
        if custom_flags is None:
            flags = ph_flags(y)
            detector = PageHinkley(mode="up", threshold=8, delta=0.01)
            for value, flag in zip(y, flags, strict=True):
                detector.update(int(value))
                if detector.drift_detected != flag:
                    raise AssertionError("River PageHinkley flag mismatch")
        else:
            flags = custom_flags

    plus = np.r_[0, np.cumsum(diff == 1)]
    minus = np.r_[0, np.cumsum(diff == -1)]
    for method, expected_tick in zip(METHODS[: len(expected)], expected, strict=True):
        standalone = method == "standalone"
        monitor = PairedMonitor(
            ADDRESSES,
            alpha=ALPHA,
            horizon=H,
            stride=STEP,
            mode="standalone" if standalone else "flags",
            followup=0 if standalone else FOLLOWUP,
        )
        last_flag = None
        first = 0
        for tick, (working, control, flag) in enumerate(zip(y, c, flags, strict=True), 1):
            if flag:
                last_flag = tick
            eligible = standalone or (last_flag is not None and tick - last_flag <= FOLLOWUP)
            reading = monitor.update(ADDRESSES[0], int(working), int(control), tick=tick, flag=bool(flag))
            if reading.eligible != eligible:
                raise AssertionError((method, tick, "eligibility"))
            if eligible:
                starts = np.arange(0, tick if standalone else last_flag, STEP)
                crossing = np.any(
                    plus[tick] - plus[starts] >= thresholds[(starts > 0).astype(int), minus[tick] - minus[starts]]
                )
                if crossing != (reading.p_value <= Q):
                    raise AssertionError((method, tick, "p-value"))
            if reading.alert:
                if first:
                    raise AssertionError((method, tick, "second release"))
                first = tick
        if first != expected_tick:
            raise AssertionError((method, expected_tick, first))


def check_flag_edges(thresholds):
    y = np.zeros(H, dtype=np.int8)
    c = np.zeros_like(y)
    flags = np.zeros(H, dtype=bool)
    required = thresholds[0, 0]
    y[:required] = 1
    flags[19] = True
    standalone = first_standalone(y, thresholds)
    gated = first_after_flag(y, flags, thresholds, standalone)
    if not (standalone == required < 20 == gated and y[19] == 0):
        raise AssertionError("Expected first gated release on a zero difference with a new flag")
    check_path(y, c, thresholds, [standalone, gated], custom_flags=flags)

    flags.fill(False)
    flags[6] = True
    for deadline, expected in ((199, 199), (200, 0)):
        y.fill(0)
        y[deadline - required : deadline] = 1
        standalone = first_standalone(y, thresholds)
        gated = first_after_flag(y, flags, thresholds, standalone)
        if standalone != deadline or gated != expected:
            raise AssertionError((deadline, standalone, gated))
        check_path(y, c, thresholds, [standalone, gated], custom_flags=flags)


def sample_case(case, seed, count, thresholds, *, smoke=False):
    index, name, d, effect, deadline = case
    rng = np.random.Generator(np.random.PCG64(np.random.SeedSequence([seed, index])))
    alternative = deadline is not None
    methods = METHODS if alternative else METHODS[:1]
    out = np.empty((count, len(methods)), dtype=np.int16)
    found = np.zeros(len(methods), dtype=bool)
    checked = []
    for offset in range(0, count, BATCH):
        uniforms = rng.random((min(BATCH, count - offset), H))
        y, c = generate(uniforms, name == "dependent", d, effect)
        release = first_releases(y, c, thresholds, alternative)
        out[offset : offset + len(y)] = release

        selected = set(range(len(y))) if smoke else ({0} if offset == 0 else set())
        for column in range(len(methods)):
            if not found[column] and release[:, column].any():
                selected.add(int(np.flatnonzero(release[:, column])[0]))
                found[column] = True
        for row in sorted(selected):
            check_path(y[row], c[row], thresholds, release[row])
            checked.append(offset + row)

    if alternative:
        standalone, gated = out.T
        if np.any((gated > 0) & ((standalone == 0) | (gated < standalone))):
            raise AssertionError("Gated release must imply a standalone release by the same hour")
    print(seed, name, count, dict(zip(methods, np.count_nonzero(out, axis=0).tolist(), strict=True)), flush=True)
    return out, checked


def confidence(successes, count):
    return {
        "estimate": successes / count,
        "lower": float(beta.ppf(TAIL, successes, count - successes + 1)) if successes else 0.0,
        "upper": float(beta.isf(TAIL, successes + 1, count - successes)) if successes < count else 1.0,
    }


def measurements(ticks, deadline):
    n = len(ticks)
    issued = int(np.count_nonzero(ticks))
    if deadline is None:
        return {
            "n": n,
            "false_alerts": issued,
            "probability": confidence(issued, n),
        }
    horizons = {}
    for horizon in HORIZONS:
        timely = (ticks >= START) & (ticks < START + horizon)
        horizons[str(horizon)] = {
            "timely": int(timely.sum()),
            "after_deadline": int((ticks >= START + horizon).sum()),
            "penalized_delay": float(np.where(timely, ticks - START + 1, horizon).mean()),
        }
    return {
        "n": n,
        "issued": issued,
        "early": int(((ticks > 0) & (ticks < START)).sum()),
        "no_release": n - issued,
        "horizons": horizons,
        "deadline": deadline,
        "power": confidence(horizons[str(deadline)]["timely"], n),
    }


def joint_decision(series):
    nulls = [
        series[str(seed)][name]["methods"]["standalone"]["probability"]
        for seed in SEEDS
        for _, name, _, _, h in CASES
        if h is None
    ]
    nmax = max(row["upper"] for row in nulls)
    if nmax <= Q:
        level = "confirmed"
    elif max(row["lower"] for row in nulls) > Q:
        level = "rejected"
    else:
        level = "inconclusive"
    decisions = {}
    for _, name, _, _, deadline in CASES:
        if deadline is None:
            continue
        decisions[name] = {}
        for method in METHODS:
            power = [series[str(seed)][name]["methods"][method]["power"] for seed in SEEDS]
            lower = min(row["lower"] for row in power)
            upper = min(row["upper"] for row in power)
            if lower >= TARGET:
                power_status = "confirmed"
            elif upper < TARGET:
                power_status = "rejected"
            else:
                power_status = "inconclusive"
            # Standalone bounds the gated level from above only.
            if level == power_status == "confirmed":
                joint = "confirmed"
            elif power_status == "rejected" or (method == "standalone" and level == "rejected"):
                joint = "rejected"
            else:
                joint = "inconclusive"
            decisions[name][method] = {
                "worst_seed_lower": lower,
                "worst_seed_upper": upper,
                "power_status": power_status,
                "joint_status": joint,
            }
    return {"level_status": level, "max_fleet_upper": K * nmax, "alternatives": decisions}


def json_bytes(data):
    return (json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


def npy_bytes(data):
    stream = io.BytesIO()
    np.save(stream, data.astype("<i2", copy=False), allow_pickle=False)
    return stream.getvalue()


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def input_hashes():
    sources = (
        HERE / "README.md",
        Path(__file__).resolve(),
        HERE / "reporting.py",
        E206 / "README.md",
        E206 / "reproduce.py",
        E206 / "report/REPORT.md",
        ROOT / "fleetcal/paired.py",
        ROOT / "fleetcal/risk.py",
    )
    hashes = {}
    for path in sources:
        data = path.read_bytes().replace(b"\r\n", b"\n")
        if path == HERE / "README.md":
            data = data.split("\n## Итог ·".encode(), 1)[0].rstrip()
        hashes[path.relative_to(ROOT).as_posix()] = sha256(data)
    return hashes


def store(relative, data, *, verify):
    path = HERE / relative
    if path.exists():
        if path.read_bytes() != data:
            raise ValueError(f"Content mismatch, preserved existing file: {relative}")
    elif verify:
        raise FileNotFoundError(path)
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(data)


def pilot_cases(thresholds, margin, protocol_hash):
    pilot = {"seed": SEEDS[0], "paths_per_case": 6, "cases": {}, "protocol_sha256": protocol_hash}
    for case in (CASES[0], CASES[2], CASES[3]):
        raw, checked = sample_case(case, SEEDS[0], 6, thresholds, smoke=True)
        pilot["cases"][case[1]] = {"control_path_indices": checked, "first_releases": raw.tolist()}
    pilot["generator_reference_paths"] = 4 * len(CASES)
    pilot["synthetic_flag_paths"] = 3
    pilot["min_feasible_log_threshold_margin"] = margin
    return json_bytes(pilot)


def run(smoke, verify):
    inputs = input_hashes()
    versions = {
        "python": platform.python_version(),
        **{module.__name__: module.__version__ for module in (np, numba, river, scipy, matplotlib)},
    }
    status_path = RESULTS / "status.json"
    if verify:
        previous = json.loads(status_path.read_text(encoding="utf-8"))
        if previous["state"] != "complete" or inputs != previous["inputs"] or versions != previous["versions"]:
            raise ValueError("Manifest state, source hashes or library versions differ")
        for name, digest in previous["artifacts"].items():
            if sha256((HERE / name).read_bytes()) != digest:
                raise ValueError(f"SHA-256 mismatch: {name}")
        print(
            f"SHA-256 verified for {len(inputs)} inputs and {len(previous['artifacts'])} existing outputs", flush=True
        )

    check_generator()
    thresholds, margin = make_thresholds()
    check_flag_edges(thresholds)
    pilot = pilot_cases(thresholds, margin, inputs["experiments/E208-paired-replication/README.md"])
    store("results/pilot.json", pilot, verify=not smoke)
    if smoke:
        print("Pilot passed: 18 simulation paths, 24 E206 generator comparisons, 3 flag edge cases", flush=True)
        return

    artifacts = {"results/pilot.json": sha256(pilot)}

    def output(relative, data):
        store(relative, data, verify=verify)
        artifacts[relative] = sha256(data)

    series = {}
    for seed in SEEDS:
        rows = series[str(seed)] = {}
        for case in CASES:
            index, name, d, effect, deadline = case
            n = 400_000 if deadline is None else 8_000
            raw, checked = sample_case(case, seed, n, thresholds)
            output(f"results/{seed}-{name}.npy", npy_bytes(raw))
            rows[name] = {
                "scenario_index": index,
                "d": d,
                "effect": effect,
                "control_path_indices": checked,
                "methods": {
                    method: measurements(raw[:, col], deadline) for col, method in enumerate(METHODS[: raw.shape[1]])
                },
            }
    summary = {
        "config": {
            "K": K,
            "H": H,
            "step": STEP,
            "first_changed_tick": START,
            "q": Q,
            "tail_per_direction": TAIL,
            "power_target": TARGET,
        },
        "series": series,
        "joint": joint_decision(series),
    }
    output("results/summary.json", json_bytes(summary))
    output("report/REPORT.md", make_report(summary, CASES, METHODS))
    output("report/replication.png", make_figure(summary, CASES, METHODS))
    if input_hashes() != inputs:
        raise ValueError("An input changed during computation")
    manifest = {
        "state": "complete",
        "inputs": inputs,
        "artifacts": artifacts,
        "versions": versions,
        "npy_layout": {"null": METHODS[:1], "alternative": METHODS, "dtype": "<i2", "no_release": 0},
        "seeds": SEEDS,
        "batch_size": BATCH,
        "numba_threads": numba.get_num_threads(),
    }
    store("results/status.json", json_bytes(manifest), verify=verify)
    print(f"{'Reproduced byte for byte' if verify else 'Generated'}: {len(artifacts)} outputs and manifest", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--smoke", action="store_true", help="run the three-case pilot")
    mode.add_argument("--verify", action="store_true", help="check SHA-256 and replay every simulation")
    args = parser.parse_args()
    run(args.smoke, args.verify)

"""Verify group capped-count calibration on measured ZeMA paths and a causal counterexample."""

import argparse
import json
import subprocess
import sys
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd
from rules import BUDGET, METHODS, emissions, leave_one_out, thresholds

from fleetcal import CappedFleetCalibration, CappedFleetMonitor

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "E07C-joint-score"))
from run import SPECS, load, standardize, trajectories

PHYSICAL_SEEDS = (202611222501, 202611222502)
SYNTHETIC_SEEDS = (202611222511, 202611222512)
CASES = {
    "normal": (),
    "pressure": (0,),
    "pressure_temperature": (0, 2),
    "whole": (0, 1, 2, 3, 4),
}
FIXED_CAP = {"one_early": 1, "one_close": 1, "two_crc": 2, "two_max": 2}


def measurements(data, repetitions):
    closure = 0.0
    calibration = 0.0
    for seed in PHYSICAL_SEEDS:
        generator = np.random.default_rng(seed)
        for repeat in range(repetitions):
            order = generator.permutation(48)
            raw = np.stack(
                [
                    np.maximum.accumulate(trajectories(data[sensor], order[:4])[:, :, index], axis=-1)
                    for sensor, index in SPECS.items()
                ],
                axis=1,
            )
            scaled = standardize(raw, order[4:8]).transpose(0, 2, 3, 1)
            for count in (20, 40):
                members = order[8 : 8 + count]
                matrix = scaled[0, members, -1]
                rows = []
                for position, role in enumerate(members):
                    reference = np.delete(matrix, position, axis=0)
                    began = perf_counter()
                    cutoffs = thresholds(reference)
                    calibration += perf_counter() - began
                    for scenario, alternatives in CASES.items():
                        mixed = scaled[0, role].copy()
                        if alternatives:
                            mixed[:, alternatives] = scaled[1, role][:, alternatives]
                        changed = np.isin(np.arange(mixed.shape[1]), alternatives)
                        for method, cutoff in zip(METHODS, cutoffs, strict=True):
                            began = perf_counter()
                            time = emissions(mixed, cutoff, method)
                            closure += perf_counter() - began
                            if repeat == 0 and position == 0 and method == "one_early":
                                cal = CappedFleetCalibration(reference, max_alerts=1)
                                monitor = CappedFleetMonitor(cal, horizon=len(mixed))
                                online = np.zeros(mixed.shape[1], dtype=int)
                                for hour, values in enumerate(mixed, 1):
                                    emitted = monitor.observe(values)
                                    online[list(emitted)] = hour
                                np.testing.assert_array_equal(time, online)
                            true_times = time[changed & (time > 0)]
                            rows.append(
                                {
                                    "seed": seed,
                                    "repeat": repeat,
                                    "bank": count - 1,
                                    "role": int(role),
                                    "scenario": scenario,
                                    "method": method,
                                    "ready": bool(np.isfinite(cutoff).all()),
                                    "alerts": int((time > 0).sum()),
                                    "false": int(((time > 0) & ~changed).sum()),
                                    "true": len(true_times),
                                    "changed": len(alternatives),
                                    "first_true": int(true_times.min()) if true_times.size else np.nan,
                                }
                            )
                result = pd.DataFrame(rows)
                capped = result[result.method.isin(FIXED_CAP)]
                if (capped.groupby(["method", "scenario"]).false.mean() > BUDGET + 1e-14).any():
                    raise AssertionError("capped risk failed under preserved healthy paths")
                null = result[result.scenario.eq("normal")].pivot(index="role", columns="method", values="alerts")
                np.testing.assert_array_equal(null.one_early, null.one_close)
                yield result, calibration, closure


def summaries(rows):
    within = rows.assign(any_true=rows.true.gt(0), any_false=rows.false.gt(0))
    keys = ["bank", "scenario", "method"]
    out = []
    for key, values in within.groupby(keys):
        by_draw = values.groupby(["seed", "repeat"]).false.mean().to_numpy()
        ci = []
        for seed in (72100, 72101):
            rng = np.random.default_rng(seed)
            resampled = by_draw[rng.integers(len(by_draw), size=(4000, len(by_draw)))].mean(axis=1)
            ci.append(np.quantile(resampled, [0.025, 0.975]).tolist())
        changed = int(values.changed.iloc[0])
        d = {
            **dict(zip(keys, key, strict=True)),
            "roles": len(values),
            "ready": float(values.ready.mean()),
            "expected_false": float(values.false.mean()),
            "peak_exact_false": float(by_draw.max()),
            "any_false": float(values.any_false.mean()),
            "expected_false_interval": json.dumps(ci),
            "any_true": float(values.any_true.mean()),
            "fraction_true": float(values.true.mean() / changed) if changed else np.nan,
            "median_first_true": float(values.first_true.median()) if values.first_true.notna().any() else np.nan,
        }
        out.append(d)
    return pd.DataFrame(out)


def synthetic(repetitions):
    rows = []
    count = 100
    for seed in SYNTHETIC_SEEDS:
        generator = np.random.default_rng(seed)
        for members in (5, 20):
            for repeat in range(repetitions):
                stable = np.sqrt(0.6) * generator.normal(size=(count, 1)) + np.sqrt(0.4) * generator.normal(
                    size=(count, members)
                )
                mixed = stable.copy()
                mixed[:, 1:] += 8
                for mode in ("fixed", "median_coupled"):
                    if mode == "fixed":
                        null, changed = np.abs(stable), np.abs(mixed)
                    else:
                        null = np.abs(stable - np.median(stable, axis=1, keepdims=True))
                        changed = np.abs(mixed - np.median(mixed, axis=1, keepdims=True))
                    single = leave_one_out(null, BUDGET, 1)
                    crc = leave_one_out(null, BUDGET, 2)
                    max2 = leave_one_out(null, BUDGET / 2, 1)
                    if np.any(crc > max2):
                        raise AssertionError("capped count threshold is stricter than max substitution")
                    if repeat == 0:
                        for i in range(count):
                            reference = np.delete(null, i, axis=0)
                            if CappedFleetCalibration(reference, max_alerts=2).threshold != crc[i]:
                                raise AssertionError("leave-one-out shortcut differs from public calibrator")
                    for method, cap, cutoff in (
                        ("uncapped_max", members, single),
                        ("one_close", 1, single),
                        ("two_crc", 2, crc),
                        ("two_max", 2, max2),
                    ):
                        for label, scores in (("normal", null), ("mixed", changed)):
                            greatest = np.argsort(-scores, axis=1, kind="stable")[:, :cap]
                            active = np.take_along_axis(scores, greatest, axis=1) > cutoff[:, None]
                            false = active.sum(axis=1) if label == "normal" else ((greatest == 0) & active).sum(axis=1)
                            true = ((greatest != 0) & active).any(axis=1) if label == "mixed" else np.zeros(count)
                            rate = false.mean()
                            if method != "uncapped_max" and (label == "normal" or mode == "fixed") and rate > BUDGET:
                                raise AssertionError("capped risk failed under its null domination assumptions")
                            rows.append(
                                {
                                    "seed": seed,
                                    "repeat": repeat,
                                    "members": members,
                                    "mode": mode,
                                    "scenario": label,
                                    "method": method,
                                    "expected_false": rate,
                                    "any_true": true.mean(),
                                    "crc_strictly_lower": float((crc < max2).mean()),
                                }
                            )
    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    began = perf_counter()
    data = load()
    loaded = perf_counter() - began
    cases = []
    for result, calibration, replay in measurements(data, 3 if args.smoke else 64):
        cases.append(result)
    physical = pd.concat(cases, ignore_index=True)
    modeled = synthetic(3 if args.smoke else 800)
    timing = {
        "physical_rows": len(physical),
        "synthetic_draw_results": len(modeled),
        "load": loaded,
        "physical_calibration": calibration,
        "physical_selection": replay,
    }
    if not args.smoke:
        output = ROOT / "results"
        output.mkdir(exist_ok=True)
        physical.to_csv(output / "physical.csv.gz", index=False)
        summaries(physical).to_csv(output / "physical_summary.csv", index=False)
        modeled.to_csv(output / "synthetic.csv.gz", index=False)
        grouping = ["members", "mode", "scenario", "method"]
        modeled.groupby(grouping).agg(
            expected_false=("expected_false", "mean"),
            peak_exact_false=("expected_false", "max"),
            any_true=("any_true", "mean"),
            crc_strictly_lower=("crc_strictly_lower", "mean"),
        ).to_csv(output / "synthetic_summary.csv")
        (output / "runtime.json").write_text(json.dumps(timing, indent=2) + "\n", encoding="utf-8")
    for program in ("wind_case.py", "benchmark_runtime.py"):
        cmd = [sys.executable, "-X", "utf8", str(ROOT / program)]
        subprocess.run([*cmd, "--smoke"] if args.smoke else cmd, check=True)
    print(json.dumps(timing))


if __name__ == "__main__":
    main()

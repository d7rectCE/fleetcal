"""Verify the generic loss path interface against three archived replays."""

import argparse
import json
import runpy
from pathlib import Path

import numpy as np

from fleetcal import LossPathPolicy

HERE = Path(__file__).resolve().parent


def previous(folder):
    directory = HERE.parent / folder
    return runpy.run_path(str(directory / "replay.py")), directory / "results" / "paths.npz"


def replay(calibration, losses):
    monitor = calibration.start_period()
    for loss in losses:
        monitor.observe(loss)
    return monitor.result().alarm_at or 0


def compare(calibration, losses, expected, label, summary):
    for i, (path, original) in enumerate(zip(losses, expected, strict=True)):
        result = replay(calibration, path)
        summary["decisions"] += 1
        if result != original:
            summary["mismatches"].append([*label, i, result, int(original)])


def compare_cutoff(actual, expected, label, summary):
    error = abs(actual - expected)
    summary["thresholds"] += 1
    summary["max_threshold_error"] = max(summary["max_threshold_error"], error)
    if not np.isclose(actual, expected, atol=1e-10, rtol=1e-10):
        summary["threshold_mismatches"].append([*label, actual, float(expected)])


def counters():
    return {"decisions": 0, "mismatches": [], "thresholds": 0, "threshold_mismatches": [], "max_threshold_error": 0.0}


def hydraulic(folder, name):
    source, filename = previous(folder)
    _, _, values = source["load"]()
    cases = ((60, 1),) if name == "E69" else source["POLICIES"]
    counts = counters()
    with np.load(filename, allow_pickle=False) as old:
        for seed in source["SEEDS"]:
            train = old[f"fit_{seed}"]
            targets = old[f"targets_{seed}"]
            phase = np.median(values[:, 0, 0, train], axis=-2)
            losses = np.abs(values - phase[:, None, None, None, :])
            for end, step in cases:
                policy = LossPathPolicy(end, range(10, end + 1, step), minimum_targets=10)
                key = str(seed) if name == "E69" else f"{seed}_{end}_{step}"
                cut_key = "thresholds" if name == "E69" else "threshold"
                thresholds, releases = (
                    old[f"{cut_key}_{key}"],
                    old[f"alarms_{key}" if name == "E69" else f"alerts_{key}"],
                )
                for role, target in enumerate(targets):
                    bank = targets[targets != target]
                    for model in range(2):
                        calibration = policy.calibrate(losses[model, 0, 0, bank, :end], level=0.025)
                        label = (seed, end, step, int(target), model)
                        compare_cutoff(calibration.period.threshold, thresholds[model, role], label, counts)
                        series = losses[model, :, :, target, :end].reshape(-1, end)
                        compare(calibration, series, releases[model, :, :, role].ravel(), label, counts)
    return counts


def metropt():
    source, filename = previous("E71-metropt-stale-forecast")
    calendar, _, values = source["load"]()
    policy = LossPathPolicy(360, range(6, 361, 6), minimum_targets=6)
    counts = counters()
    with np.load(filename, allow_pickle=False) as old:
        bank, test = (old[key] for key in ("bank_idx", "test_idx"))
        starts = (old["hours"] - np.datetime64(calendar[0], "s")).astype("timedelta64[s]").astype(int) // 10
        ticks = starts[:, None] + np.arange(360)
        cutoffs, releases = old["thresholds"][test[0]], old["alarms"][test]
        normal = np.abs(values[ticks] - values[ticks - 1])
        stale = np.abs(values[ticks] - values[ticks - 60])
    for model in range(2):
        calibration = policy.calibrate(normal[bank, :, model], level=0.025)
        compare_cutoff(calibration.period.threshold, cutoffs[model], (model,), counts)
        for index, losses in enumerate((normal, stale)):
            compare(calibration, losses[test, :, model], releases[:, index, model] * 6, (model, index), counts)
    return counts


def boundaries():
    policy = LossPathPolicy(3, (2, 3), minimum_targets=2)
    calm = (0, 0, 0)
    path = (4, 4, 4)
    unavailable = (None, None, None)
    small = policy.calibrate([calm] * 38, level=0.025)
    incomplete_bank = policy.calibrate([calm] * 38 + [unavailable], level=0.025)
    empirical = policy.calibrate([calm] * 39, level=0.025)
    observed = empirical.start_period()
    no_targets = empirical.start_period()
    assert not observed.observe(4)
    assert observed.result().status == "observing"
    assert observed.observe(4)
    for tick in unavailable:
        assert not no_targets.observe(tick)
    assert observed.result().p_value is None
    assert no_targets.result().status == "insufficient_observations"
    assert all(replay(bank, path) == 0 for bank in (small, incomplete_bank))
    assert (
        small.start_period().result().status
        == incomplete_bank.start_period().result().status
        == "insufficient_reference"
    )
    return {
        "observed_alarm": observed.result().alarm_at,
        "empirical_p_value": observed.result().p_value,
        "no_target": no_targets.result().status,
        "short_bank": small.start_period().result().status,
        "unavailable_reference": incomplete_bank.start_period().result().status,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    result = {"boundaries": boundaries()}
    if not args.smoke:
        result["E69"] = hydraulic("E69-hydraulic-forecast-fleet", "E69")
        result["E70"] = hydraulic("E70-hydraulic-transfer-grid", "E70")
        result["E71"] = metropt()
        output = HERE / "results"
        output.mkdir(exist_ok=True)
        (output / "summary.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result))


if __name__ == "__main__":
    main()

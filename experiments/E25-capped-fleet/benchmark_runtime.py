"""Measure overhead of the public fleet and group paths on ready detector scores."""

import argparse
import json
from pathlib import Path
from statistics import median
from timeit import repeat

import numpy as np
from rules import emissions

from fleetcal import CappedFleetCalibration, CappedFleetMonitor, PeriodCalibration, PeriodMonitor

ROOT = Path(__file__).resolve().parent
H = 720
REFERENCE = 99


def check_and_time(members, rng, repetitions):
    bank = rng.normal(size=(REFERENCE, members))
    paths = rng.normal(size=(H, members))

    def fit_fleet():
        return CappedFleetCalibration(bank, max_alerts=1)

    def fit_group():
        return PeriodCalibration(bank.max(axis=1), horizon=H, level=0.05)

    fleet = fit_fleet()
    group = fit_group()
    quiet = np.minimum(paths, fleet.threshold)
    paths = quiet.copy()
    paths[99, 0] = 30.0

    def step_fleet(values=paths):
        monitor = CappedFleetMonitor(fleet, horizon=H)
        first = None
        for tick, scores in enumerate(values, 1):
            chosen = monitor.observe(scores)
            if chosen:
                first = tick
        return first

    def step_group():
        monitor = PeriodMonitor(group)
        for scores in paths:
            monitor.observe(float(scores.max()))
        return monitor.result().alarm_at

    def batch_fleet():
        ticks = emissions(paths, fleet.threshold, "one_early")
        return int(ticks.max()) or None

    first = step_fleet()
    assert first == step_group() == batch_fleet() == 100
    assert step_fleet(quiet) is None
    assert fleet.threshold == group.threshold
    return {
        "members": members,
        "horizon": H,
        "reference_periods": REFERENCE,
        "group_fit_us": 1e6 * median(repeat(fit_group, number=repetitions, repeat=5)) / repetitions,
        "fleet_fit_us": 1e6 * median(repeat(fit_fleet, number=repetitions, repeat=5)) / repetitions,
        "group_tick_us": 1e6 * median(repeat(step_group, number=repetitions, repeat=5)) / (repetitions * H),
        "fleet_tick_us": 1e6 * median(repeat(step_fleet, number=repetitions, repeat=5)) / (repetitions * H),
        "fleet_quiet_tick_us": 1e6
        * median(repeat(lambda: step_fleet(quiet), number=repetitions, repeat=5))
        / (repetitions * H),
        "vector_period_us": 1e6 * median(repeat(batch_fleet, number=repetitions, repeat=5)) / repetitions,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    rng = np.random.default_rng(202611222520)
    rows = [check_and_time(k, rng, 1 if args.smoke else 6) for k in (6, 14, 100)]
    output = json.dumps(rows, indent=2)
    if not args.smoke:
        (ROOT / "results" / "runtime_benchmark.json").write_text(output + "\n", encoding="utf-8")
    print(output)


if __name__ == "__main__":
    main()

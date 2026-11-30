"""Joint empirical p-values from aligned streams in the real hydraulic experiment."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from fleetcal import PeriodCalibration, PeriodMonitor

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "E05J-real-score-transfer"))
from hydraulic_cycles import COOLING, H, load, trajectories

SPECS = {"PS1": 1, "FS1": 1, "TS1": 0, "VS1": 2, "EPS1": 1}
FIRST_SEED = 202611212007
REPEATS = 128
Q = 0.05


def standardize(scores, scale_ref):
    end = scores[0, :, :, -1][:, scale_ref]
    med = np.median(end, axis=1)
    upper = np.quantile(end, 0.90, axis=1)
    scale = np.maximum(upper - med, np.maximum(np.abs(med) * 0.1, 1e-12))
    return (scores - med[:, None, None]) / scale[:, None, None]


def combine(severities):
    return np.array([severities.max(axis=0), np.maximum(severities, 0).mean(axis=0)])


def decisions(reference, outcome):
    monitor = PeriodMonitor(PeriodCalibration(reference, horizon=H, level=Q, null_basis="exchangeable_maxima"))
    for value in outcome:
        monitor.observe(value)
    return monitor.result()


def evaluate(data):
    for seed in range(FIRST_SEED, FIRST_SEED + REPEATS):
        order = np.random.default_rng(seed).permutation(48)
        fit, scale_ref, ref, test = np.split(order, [8, 16, 36])
        score = np.stack(
            [
                np.maximum.accumulate(trajectories(data[sensor], fit)[:, :, index, :], axis=-1)
                for sensor, index in SPECS.items()
            ],
            axis=1,
        )
        severity = standardize(score, scale_ref)
        null = combine(severity[0])
        for index, efficiency in enumerate(COOLING):
            for group in test:
                situations = [("whole", severity[index, :, group, :], score[index, :, group, :])]
                if index:
                    whole = severity[0, :, group, :].copy()
                    whole[0] = severity[index, 0, group, :]
                    local = score[0, :, group, :].copy()
                    local[0] = score[index, 0, group, :]
                    situations.append(("pressure_only", whole, local))
                for scenario, paths, raw in situations:
                    assert np.all(np.diff(paths, axis=-1) >= 0)
                    for j, policy in enumerate(("max", "mean_positive")):
                        result = decisions(null[j, ref, -1], combine(paths)[j])
                        yield {
                            "seed": seed,
                            "group": group,
                            "efficiency": efficiency,
                            "scenario": scenario,
                            "policy": policy,
                            "p": result.p_value,
                            "alarm_at": result.alarm_at,
                        }
                    local_times = [
                        decisions(score[0, j, ref, -1], observation).alarm_at for j, observation in enumerate(raw)
                    ]
                    earliest = min((t for t in local_times if t is not None), default=None)
                    yield {
                        "seed": seed,
                        "group": group,
                        "efficiency": efficiency,
                        "scenario": scenario,
                        "policy": "any_local_uncorrected",
                        "p": None,
                        "alarm_at": earliest,
                    }


def main():
    observed = pd.DataFrame(evaluate(load()))
    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    observed.to_csv(out / "joint.csv", index=False)
    print(
        observed.assign(alarm=observed.alarm_at.notna())
        .groupby(["scenario", "efficiency", "policy"])
        .alarm.mean()
        .round(4)
        .unstack()
        .to_string()
    )


if __name__ == "__main__":
    main()

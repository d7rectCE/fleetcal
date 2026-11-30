"""Replay E09C's four calendar banks through the public monitor."""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from time import perf_counter
from zipfile import ZipFile

import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parent
E09 = BASE.parent / "E09-rtu-labelled-transfer"
sys.path.insert(0, str(BASE.parents[1]))
sys.path.insert(0, str(E09))
import run as rtu
from run_phase import HORIZON, MINIMUM_OBSERVATIONS

from fleetcal import PeriodCalibration, PeriodMonitor, RegimeCalibration


def site_rows(frames, site, archive_rows, detectors, counts):
    profile = rtu.Profile(frames["fit"], "hour")
    parts = [frames[key] for key in ("scale", "bank", "test", "fault_dates")]
    scale, bank, normal, fault = [rtu.score_paths(profile.errors(part) / profile.scale, HORIZON) for part in parts]
    bank_hours = parts[1].index[::HORIZON].hour.to_numpy()
    indexed = (
        archive_rows.loc[archive_rows.site.eq(site)]
        .set_index(["detector", "channel", "q", "split", "start"])
        .sort_index()
    )
    started = perf_counter()
    for detector in detectors:
        local = (bank[detector], normal[detector], fault[detector])
        combined = rtu.joint_paths(scale[detector], *local)
        candidates = [(name, *(path[:, :, i] for path in local)) for i, name in enumerate(rtu.CHANNELS)]
        for channel, reference, normals, faults in [*candidates, ("group", *combined)]:
            maxima = rtu.maxima(reference)
            for q in (0.05,) if channel == "group" else (0.05, 0.025):
                calibrations = {
                    str(hour): PeriodCalibration(
                        maxima[(bank_hours == hour) & rtu.covered(reference)],
                        horizon=HORIZON,
                        level=q,
                        minimum_observations=MINIMUM_OBSERVATIONS,
                    )
                    for hour in (0, 6, 12, 18)
                }
                registry = RegimeCalibration(calibrations)
                for split, paths, dates in zip(
                    ("normal", "fault"), (normals, faults), (parts[2].index, parts[3].index)
                ):
                    expected = indexed.loc[(detector, channel, q, split), :]
                    outcomes = []
                    for date, path in zip(dates[::HORIZON], paths):
                        regime = str(date.hour)
                        monitor = registry.monitor(regime)
                        for score in path:
                            monitor.observe(score if np.isfinite(score) else None)
                        result = monitor.result()
                        counts[result.status] += 1
                        assert result.regime == regime
                        assert result.calibration_periods == len(calibrations[regime].maxima)
                        assert result.p_value is None
                        supported = result.status in ("alarm", "no_alarm")
                        qualified = result.observations >= MINIMUM_OBSERVATIONS
                        outcomes.append(
                            {
                                "start": date,
                                "qualified": qualified,
                                "tail": result.tail if qualified else np.nan,
                                "alarm": int(result.alarm_at is not None) if supported else np.nan,
                                "delay_minutes": 10 * result.alarm_at if result.alarm_at is not None else np.nan,
                            }
                        )
                    actual = pd.DataFrame(outcomes).set_index("start")
                    pd.testing.assert_frame_equal(actual, expected[actual.columns], check_dtype=False, check_freq=False)
                unknown = registry.monitor("maintenance")
                for _ in range(HORIZON):
                    assert not unknown.observe(1e9)
                decision = unknown.result()
                assert decision.status == "unsupported_regime" and decision.p_value is None and decision.tail is None
                counts[decision.status] += 1
    return perf_counter() - started


def duty_case():
    bank = pd.read_csv(BASE.parent / "E08-operational-recovery/results/duty-full/duty_bank.csv")["maximum"]
    calibration = PeriodCalibration(bank, horizon=1, level=0.05, score_upper_bound=1)
    monitor = PeriodMonitor(calibration)
    assert not monitor.observe(1)
    result = monitor.result()
    assert result.status == "unreachable_threshold"
    assert result.tail == 0.25
    return {
        "status": result.status,
        "bank_size": len(bank),
        "rank_floor": calibration.rank_floor,
        "min_attainable_tail": calibration.minimum_tail,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    output = BASE / "results" / ("smoke.json" if args.smoke else "full.json")
    output.parent.mkdir(parents=True, exist_ok=True)
    began = perf_counter()
    counts = Counter()
    checksums = {}
    archived = pd.read_csv(E09 / "results/phase-full/blocks.csv", parse_dates=["start"])
    archived = archived.loc[archived.policy.eq("four_phases")]
    chronology_seconds = 0.0
    with ZipFile(E09 / "input/field.zip") as source:
        for site, spec in rtu.SITES.items():
            normal, checksums[spec["normal"]] = rtu.load(source, spec["normal"])
            fault, checksums[spec["fault"]] = rtu.load(source, spec["fault"])
            frames = {
                key: rtu.take(normal if key != "fault_dates" else fault, spec[key])
                for key in ("fit", "scale", "bank", "test", "fault_dates")
            }
            detectors = ("ewma",) if args.smoke else ("ewma", "cusum", "mean_1h")
            chronology_seconds += site_rows(frames, site, archived, detectors, counts)
            if args.smoke:
                break
    info = {
        "source_csv_sha256": checksums,
        "status_counts": counts,
        "duty_at_bound": duty_case(),
        "comparison_seconds": chronology_seconds,
        "elapsed_seconds": perf_counter() - began,
    }
    rendered = json.dumps(info, indent=2)
    output.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()

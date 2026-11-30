"""Test labelled, delayed, recent calibration banks on E10's frozen scores."""

import argparse
import json
from pathlib import Path
from time import perf_counter

import external_ahu as ahu
import numpy as np
import pandas as pd
from run_early import release_path

from fleetcal.period import empirical_tail, strict_threshold

POLICIES = ("frozen_full", "frozen_59", "rolling_lag7", "rolling_lag1")
LABEL_LAGS = {"rolling_lag7": 7, "rolling_lag1": 1}
MAX_RECENT = 59


def banks_for_policy(bank_path, test_path, historical_normal, test_normal, policy):
    history = ahu.rtu.maxima(bank_path)
    test = ahu.rtu.maxima(test_path)
    historical_days = np.flatnonzero(np.isfinite(history) & historical_normal)
    usable_days = np.flatnonzero(np.isfinite(test) & test_normal)
    historical_scores = history[historical_days]
    bank_origin = len(historical_normal)
    if policy.startswith("frozen"):
        selected = slice(None) if policy == "frozen_full" else slice(-MAX_RECENT, None)
        ordered = tuple(sorted(historical_scores[selected]))
        latest = int(historical_days[-1] - bank_origin) if len(historical_days) else None
        return [(ordered, latest, 0)] * len(test_path)
    day_numbers = np.arange(len(test_path))
    label_lag = LABEL_LAGS[policy]
    labelled_counts = np.searchsorted(usable_days, day_numbers - label_lag - 1, side="right")
    dated = np.concatenate((historical_days - bank_origin, usable_days))
    scores = np.concatenate((historical_scores, test[usable_days]))
    records = []
    for count in labelled_counts:
        stop = len(historical_days) + count
        first = max(0, stop - MAX_RECENT)
        latest = int(dated[stop - 1]) if stop else None
        records.append((tuple(sorted(scores[first:stop])), latest, min(MAX_RECENT, int(count))))
    return records


def decisions(path, banks, level):
    thresholds = np.array([strict_threshold(reference, level) for reference, _, _ in banks])
    usable = np.isfinite(path).any(axis=1)
    available = usable & np.isfinite(thresholds)
    cross = path > thresholds[:, None]
    times = np.where(cross.any(axis=1), cross.argmax(axis=1) + 1, np.nan)
    return {
        "bank_size": [len(reference) for reference, _, _ in banks],
        "latest_ref_test_day": [day for _, day, _ in banks],
        "n_released_test_days": [count for _, _, count in banks],
        "raw_tail": [
            empirical_tail(reference, score) if observed else np.nan
            for (reference, _, _), score, observed in zip(banks, ahu.rtu.maxima(path), usable)
        ],
        "threshold": thresholds,
        "usable": usable,
        "available": available,
        "first_alarm": times,
    }


def assess(building, unit, frame, dates):
    values = ahu.normalized_errors(frame, by_hour=True)
    if values is None:
        return []
    return assess_profile(building, unit, frame, dates, values, "hour", POLICIES)


def assess_profile(building, unit, frame, dates, values, profile, policies):
    roles, onset = ahu.classification(frame)
    scale_start = ahu.FIT_DAYS
    bank_start = scale_start + ahu.SCALE_DAYS
    test_start = bank_start + ahu.BANK_DAYS
    context = pd.DataFrame(
        {
            "day": dates[test_start:],
            "unit": unit,
            "truth": roles[test_start:],
            "onset": onset[test_start:],
            "test_day": np.arange(len(dates) - test_start),
        }
    )
    normal_scale = roles[scale_start:bank_start] == "normal"
    normal_bank = roles[bank_start:test_start] == "normal"
    normal_test = roles[test_start:] == "normal"
    tables = []
    for detector, path in ahu.rtu.score_paths(values, ahu.HORIZON).items():
        scaling = path[scale_start:bank_start][normal_scale]
        bank, test = path[bank_start:test_start], path[test_start:]
        pathways = [(name, bank[:, :, i], test[:, :, i]) for i, name in enumerate(ahu.CHANNELS)]
        if ahu.rtu.covered(scaling[:, :, 0]).sum() >= 2:
            joint_bank, joint_test = ahu.rtu.joint_paths(scaling, bank, test)
        else:
            joint_bank, joint_test = np.full(bank.shape[:2], np.nan), np.full(test.shape[:2], np.nan)
        pathways.append(("group", joint_bank, joint_test))
        label = "mean_6h" if detector == "mean_1h" else detector
        for channel, bank_path, test_path in pathways:
            reference = release_path(bank_path, "full")
            evaluated = release_path(test_path, "full")
            for policy in policies:
                banks = banks_for_policy(reference, evaluated, normal_bank, normal_test, policy)
                for level in (0.05,) if channel == "group" else (0.05, 0.025):
                    tables.append(
                        context.assign(
                            building=building,
                            profile=profile,
                            detector=label,
                            channel=channel,
                            q=level,
                            policy=policy,
                            **decisions(evaluated, banks, level),
                        )
                    )
    return tables


def summarize(blocks):
    summary, paired = [], []
    for key, data in blocks.groupby(ahu.KEYS, sort=False):
        spec = dict(zip(ahu.KEYS, key))
        policies = dict(tuple(data.groupby("policy")))
        baseline = policies["frozen_full"]
        for policy, records in policies.items():
            summary.append({**spec, "policy": policy, **ahu.counts(records)})
            if policy == "frozen_full":
                continue
            frame_key = ["unit", "day"]
            base_index = baseline.loc[baseline.available].set_index(frame_key).index
            candidate_index = records.loc[records.available].set_index(frame_key).index
            common = base_index.intersection(candidate_index)
            matched_baseline = baseline.set_index(frame_key).loc[common].reset_index()
            matched_candidate = records.set_index(frame_key).loc[common].reset_index()
            paired.append(
                {
                    **spec,
                    "policy": policy,
                    **{f"baseline_{key}": value for key, value in ahu.counts(matched_baseline).items()},
                    **{f"candidate_{key}": value for key, value in ahu.counts(matched_candidate).items()},
                }
            )
    return pd.DataFrame(summary), pd.DataFrame(paired)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=ahu.BASE / "input")
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    output = ahu.BASE / "results" / ("recent-smoke" if args.smoke else "recent-full")
    output.mkdir(parents=True, exist_ok=True)
    started = perf_counter()
    rows = []
    for building in ahu.CHECKSUMS:
        dataset, dates, _ = ahu.load(args.input / f"{building}.csv", building)
        grid = pd.date_range(dates[0], dates[-1] + pd.Timedelta(days=1), freq="h", inclusive="left")
        units = sorted(dataset.unit.unique())
        for unit in units[:3] if args.smoke else units:
            frame = dataset.loc[dataset.unit.eq(unit)].set_index("start").reindex(grid)
            rows.extend(assess(building, unit, frame, dates))
        if args.smoke:
            break
    blocks = pd.concat(rows, ignore_index=True)
    summary, paired = summarize(blocks)
    summary.to_csv(output / "summary.csv", index=False)
    paired.to_csv(output / "paired.csv", index=False)
    ahu.fleet_budget(blocks).to_csv(output / "budget.csv", index=False)
    blocks.to_csv(output / "blocks.csv.gz", index=False, compression={"method": "gzip", "compresslevel": 1})
    info = json.dumps(
        {"input_md5": ahu.CHECKSUMS, "elapsed_seconds": perf_counter() - started, "rows": len(blocks)}, indent=2
    )
    (output / "run.json").write_text(info + "\n", encoding="utf-8")
    print(info)


if __name__ == "__main__":
    main()

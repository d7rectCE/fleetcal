"""Select an empirical operating cutoff before replaying the late E10 test."""

import argparse
import json
import math
from pathlib import Path
from time import perf_counter

import external_ahu as ahu
import numpy as np
import pandas as pd
from run_early import calibrate, release_path

FACTORS = (1.0, 0.75, 0.5, 0.375, 0.25)
TASKS = (*ahu.CHANNELS, "group", "park")
KEYS = ["building", "detector", "task"]
TARGET = 0.05
RANK_DAYS, GAP_DAYS, DEVELOPMENT_DAYS = 90, 7, 36


def path_decision(reference, evaluate, level, factor):
    calibration = calibrate(reference, level * factor)
    available = np.isfinite(calibration.threshold) & np.isfinite(evaluate).any(axis=1)
    cross = evaluate > calibration.threshold
    times = np.where(cross.any(axis=1), cross.argmax(axis=1) + 1, np.nan)
    return available, times


def result_frame(rows, available, first, events, factor, task):
    return rows.assign(
        available=available,
        first_alarm=first,
        alarm_count=np.where(available, events, np.nan),
        factor=factor,
        task=task,
    )


def unit_rows(building, unit, frame, dates):
    residuals = ahu.normalized_errors(frame, by_hour=True)
    if residuals is None:
        return []
    roles, onset = ahu.classification(frame)
    begin_scale = ahu.FIT_DAYS
    begin_ref = begin_scale + ahu.SCALE_DAYS
    end_ref = begin_ref + RANK_DAYS
    begin_dev = end_ref + GAP_DAYS
    end_dev = begin_dev + DEVELOPMENT_DAYS
    begin_late = end_dev + GAP_DAYS
    assert begin_late == begin_ref + ahu.BANK_DAYS
    selected = np.r_[np.arange(begin_dev, end_dev), np.arange(begin_late, len(dates))]
    context = pd.DataFrame(
        {
            "building": building,
            "unit": unit,
            "day": dates[selected],
            "truth": roles[selected],
            "onset": onset[selected],
            "stage": np.where(selected < end_dev, "development", "late"),
        }
    )
    normal_scale = roles[begin_scale:begin_ref] == "normal"
    normal_bank = roles[begin_ref:end_ref] == "normal"
    records = []
    for detector, path in ahu.rtu.score_paths(residuals, ahu.HORIZON).items():
        scaling = path[begin_scale:begin_ref][normal_scale]
        bank = path[begin_ref:end_ref][normal_bank]
        evaluated = path[selected]
        local = [(bank[:, :, i], evaluated[:, :, i]) for i in range(len(ahu.CHANNELS))]
        if ahu.rtu.covered(scaling[:, :, 0]).sum() >= 2:
            joint = ahu.rtu.joint_paths(scaling, bank, evaluated)
        else:
            joint = (np.full(bank.shape[:2], np.nan), np.full(evaluated.shape[:2], np.nan))
        paths = [(release_path(b, "full"), release_path(x, "full")) for b, x in [*local, joint]]
        rows = context.assign(detector="mean_6h" if detector == "mean_1h" else detector)
        for factor in FACTORS:
            for task, (reference, evaluation) in zip(TASKS, paths):
                supported, times = path_decision(reference, evaluation, TARGET, factor)
                records.append(result_frame(rows, supported, times, np.isfinite(times).astype(int), factor, task))
            (support_a, time_a), (support_b, time_b) = [path_decision(*pair, TARGET / 2, factor) for pair in paths[:2]]
            supported = support_a & support_b
            times = np.where(supported, np.fmin(time_a, time_b), np.nan)
            count = np.isfinite(time_a).astype(int) + np.isfinite(time_b).astype(int)
            records.append(result_frame(rows, supported, times, count, factor, "park"))
    return records


def estimate(rows):
    stats = ahu.counts(rows)
    loss = rows.loc[rows.truth.eq("normal") & rows.available].set_index("day").alarm_count
    # The earliest alarm controls delay in the pair, while both alarms count towards E[V].
    weekly = (loss.index - loss.index.min()).days // 7 if len(loss) else []
    return {**stats, **ahu.rtu.row(loss), "alarms": int(loss.sum()) if len(loss) else None, "weeks": len(set(weekly))}


def select(development):
    selected = []
    for key, group in development.groupby(KEYS, sort=False):
        reference = group.loc[group.factor.eq(1), "covered"].iat[0]
        sufficiently_supported = group.covered.ge(max(100, 0.9 * reference)) & group.weeks.ge(5) & (reference > 0)
        for choice, passes in (
            ("empirical_choice", group.rate.le(TARGET)),
            ("weekly_choice", group[["week_hi", "week_repl_hi"]].max(axis=1).le(TARGET)),
        ):
            factor = group.loc[sufficiently_supported & passes, "factor"].max()
            selected.append(
                {**dict(zip(KEYS, key)), "choice": choice, "factor": factor, "baseline_development_covered": reference}
            )
    return pd.DataFrame(selected)


def report(blocks, output):
    scores = [
        {**dict(zip([*KEYS, "factor", "stage"], key)), **estimate(rows)}
        for key, rows in blocks.groupby([*KEYS, "factor", "stage"], sort=False)
    ]
    summary = pd.DataFrame(scores)
    development = summary.loc[summary.stage.eq("development")].drop(columns="stage")
    late = summary.loc[summary.stage.eq("late")].drop(columns="stage")
    choices = select(development)
    baseline = late.loc[late.factor.eq(1), [*KEYS, "covered", "onset_hits"]].rename(
        columns={"covered": "baseline_late_covered", "onset_hits": "baseline_late_onset_hits"}
    )
    outcomes = choices.merge(late, how="left", on=[*KEYS, "factor"]).merge(baseline, how="left", on=KEYS)
    outcomes["passes_descriptive"] = (
        outcomes.rate.le(TARGET)
        & outcomes.covered.ge(0.9 * outcomes.baseline_late_covered)
        & outcomes.baseline_late_onset_hits.gt(0)
        & outcomes.onset_hits.ge(0.7 * outcomes.baseline_late_onset_hits)
    )
    summary.to_csv(output / "candidates.csv", index=False)
    outcomes.to_csv(output / "chosen.csv", index=False)
    blocks.to_csv(output / "blocks.csv.gz", index=False, compression={"method": "gzip", "compresslevel": 1})
    resolution = [
        {
            "q": q,
            "rank_min_reference": math.ceil(1 / q) - 1,
            "zero_flags_independent_audit_min_at_95pct": math.ceil(math.log(0.05) / math.log1p(-q)),
        }
        for q in (0.05, 0.025, 0.005, 0.0005)
    ]
    pd.DataFrame(resolution).to_csv(output / "audit_size.csv", index=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=ahu.BASE / "input")
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    output = ahu.BASE / "results" / ("threshold-smoke" if args.smoke else "threshold-full")
    output.mkdir(parents=True, exist_ok=True)
    started = perf_counter()
    tables = []
    for building in ahu.CHECKSUMS:
        dataset, dates, _ = ahu.load(args.input / f"{building}.csv", building)
        grid = pd.date_range(dates[0], dates[-1] + pd.Timedelta(days=1), freq="h", inclusive="left")
        units = sorted(dataset.unit.unique())
        for unit in units[:3] if args.smoke else units:
            frame = dataset.loc[dataset.unit.eq(unit)].set_index("start").reindex(grid)
            tables.extend(unit_rows(building, unit, frame, dates))
        if args.smoke:
            break
    blocks = pd.concat(tables, ignore_index=True)
    report(blocks, output)
    info = json.dumps({"rows": len(blocks), "elapsed_seconds": perf_counter() - started}, indent=2)
    (output / "run.json").write_text(info + "\n", encoding="utf-8")
    print(info)


if __name__ == "__main__":
    main()

"""Reproduce the chronological external AHU test from Figshare v3."""

import argparse
import hashlib
import json
import sys
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE.parent / "E09-rtu-labelled-transfer"))
import run as rtu
from run_early import calibrate, release_path

CHECKSUMS = {
    "auditorium": "044c9faf5d99d7621edd7fb05850dfd0",
    "hospital": "3be98fc565727053878c205de03ffb4f",
    "office": "646799c043c8d0455d507cea223d370f",
}
FIT_DAYS, SCALE_DAYS, BANK_DAYS = 60, 15, 140
HORIZON = 24
CHANNELS = ["cooling_split", "supply_fan"]
NORMAL = "Normal condition"
KEYS = ["building", "profile", "detector", "channel", "q"]


def load(path, building, *, include_setpoint=False):
    with path.open("rb") as source:
        checksum = hashlib.file_digest(source, "md5").hexdigest()
    if checksum != CHECKSUMS[building]:
        raise ValueError(f"{building}: input does not match Figshare v3")
    columns = ["AHU name", "Time", "labeling", "Return temperature", "Supply air temperature", "Supply fan"]
    if include_setpoint:
        columns.append("Set point temperature")
    if building == "hospital":
        columns.append("DATE")
    raw = pd.read_csv(path, usecols=columns, low_memory=False)
    if building == "hospital":
        clock = pd.to_datetime(raw["DATE"] + " " + raw["Time"], format="%d/%m/%Y %H:%M")
    else:
        clock = pd.to_datetime(raw["Time"], format="%Y-%m-%d %H")
    numeric = raw[["Return temperature", "Supply air temperature", "Supply fan"]].apply(pd.to_numeric, errors="coerce")
    frame = pd.DataFrame(
        {
            "unit": raw["AHU name"],
            "start": clock,
            "label": raw["labeling"],
            "cooling_split": numeric["Return temperature"] - numeric["Supply air temperature"],
            "supply_fan": numeric["Supply fan"],
        }
    )
    duplicates = frame.duplicated(["unit", "start"], keep=False)
    if include_setpoint:
        frame["setpoint"] = pd.to_numeric(raw["Set point temperature"], errors="coerce")
    days = pd.date_range(clock.min().normalize(), clock.max().normalize(), freq="D")
    return frame.loc[~duplicates], days, int(duplicates.sum())


def normalized_errors(frame, by_hour, *, fit_mask=None):
    fitting = np.arange(len(frame)) < FIT_DAYS * HORIZON if fit_mask is None else fit_mask
    fit = frame.loc[fitting & frame.label.eq(NORMAL), CHANNELS].dropna()
    if len(fit) < 48:
        return None
    global_center = fit.median().to_numpy()
    centers = np.tile(global_center, (HORIZON, 1))
    if by_hour:
        for hour, group in fit.groupby(fit.index.hour):
            if len(group) >= 10:
                centers[hour] = group.median().to_numpy()
    fit_errors = fit.to_numpy() - centers[fit.index.hour]
    quartiles = np.quantile(fit_errors, [0.25, 0.75], axis=0)
    scale = np.maximum(quartiles[1] - quartiles[0], [0.2, 1.0])
    return (frame[CHANNELS].to_numpy() - centers[frame.index.hour]) / scale


def classification(frame):
    label = frame.label
    known = label.notna().to_numpy().reshape(-1, HORIZON)
    normal = label.eq(NORMAL).to_numpy().reshape(-1, HORIZON)
    was_normal = label.shift().eq(NORMAL).to_numpy().reshape(-1, HORIZON)
    faulty = known & ~normal
    first_fault = faulty.argmax(axis=1)
    has_onset = known.all(axis=1) & faulty.any(axis=1) & was_normal[np.arange(len(known)), first_fault]
    labels = np.select([normal.all(axis=1), has_onset], ["normal", "onset"], "unscored_label")
    return labels, np.where(has_onset, first_fault, np.nan)


def decision_table(bank, path, index, spec):
    records = []
    for policy in ("full", "prefix"):
        calibration = calibrate(release_path(bank, policy), spec["q"])
        values = release_path(path, policy)
        cross = values > calibration.threshold
        eligible = np.isfinite(values).any(axis=1)
        available = eligible & np.isfinite(calibration.threshold)
        threshold_hit = cross.any(axis=1)
        first = np.where(threshold_hit, cross.argmax(axis=1) + 1, np.nan)
        tail = [calibration.tails(m)[0] if ok else np.nan for m, ok in zip(rtu.maxima(values), eligible)]
        records.append(
            index.assign(
                **spec,
                policy=policy,
                raw_tail=tail,
                bank_size=len(calibration.maxima),
                rank_floor=calibration.minimum_tail,
                usable=eligible,
                available=available,
                threshold=calibration.threshold,
                first_alarm=first,
            )
        )
    return records


def evaluate_unit(building, unit, frame, dates, total_units, evidence):
    tables, availability = evidence
    roles, onset = classification(frame)
    fit_end = FIT_DAYS
    bank_start = fit_end + SCALE_DAYS
    test_start = bank_start + BANK_DAYS
    context = pd.DataFrame(
        {"day": dates[test_start:], "unit": unit, "truth": roles[test_start:], "onset": onset[test_start:]}
    )
    scale_normal = roles[fit_end:bank_start] == "normal"
    calibrate_normal = roles[bank_start:test_start] == "normal"
    monthly_normal = calibrate_normal[: BANK_DAYS // 30 * 30].reshape(-1, 30).all(axis=1)
    info = {
        "building": building,
        "unit": unit,
        "building_units": total_units,
        "known_normal_calibration_days": int(calibrate_normal.sum()),
        "complete_normal_720h": int(monthly_normal.sum()),
        "rank_floor_720h_lower_bound": 1 / (monthly_normal.sum() + 1),
        "test_days": len(context),
        "label_normal": int(context.truth.eq("normal").sum()),
        "label_onset": int(context.truth.eq("onset").sum()),
    }
    for profile in ("constant", "hour"):
        values = normalized_errors(frame, profile == "hour")
        support = {**info, "profile": profile, "fitted": values is not None, "group_scale_usable_days": 0}
        availability.append(support)
        if values is None:
            continue
        for detector, path in rtu.score_paths(values, HORIZON).items():
            scaling = path[fit_end:bank_start][scale_normal]
            scale_days = int(rtu.covered(scaling[:, :, 0]).sum())
            support["group_scale_usable_days"] = scale_days
            bank = path[bank_start:test_start][calibrate_normal]
            test = path[test_start:]
            label = "mean_6h" if detector == "mean_1h" else detector
            spec = {"building": building, "profile": profile, "detector": label}
            for index, name in enumerate(CHANNELS):
                levels = (0.05, 0.025, 0.05 / total_units) if index == 0 else (0.05, 0.025)
                for level in levels:
                    tables.extend(
                        decision_table(
                            bank[:, :, index], test[:, :, index], context, {**spec, "channel": name, "q": level}
                        )
                    )
            if scale_days >= 2:
                joint_bank, joint_test = rtu.joint_paths(scaling, bank, test)
            else:
                joint_bank = np.full(bank.shape[:2], np.nan)
                joint_test = np.full(test.shape[:2], np.nan)
            tables.extend(decision_table(joint_bank, joint_test, context, {**spec, "channel": "group", "q": 0.05}))


def counts(blocks):
    healthy = blocks.truth.eq("normal")
    episode = blocks.truth.eq("onset")
    first = blocks.first_alarm
    hit = first.notna() & first.gt(blocks.onset)
    early = first.notna() & first.le(blocks.onset)
    time = first - blocks.onset
    penalty = time.where(hit, HORIZON - blocks.onset)
    healthy_supported = healthy & blocks.available
    episodes_supported = episode & blocks.available
    healthy_flags = blocks.loc[healthy_supported].set_index("day").first_alarm.notna().astype(int)
    return {
        "normal_total": int(healthy.sum()),
        "onset_total": int(episode.sum()),
        **rtu.row(healthy_flags),
        "alarms": int(healthy_flags.sum()) if len(healthy_flags) else None,
        "onset_available": int(episodes_supported.sum()),
        "onset_hits": int((hit & episodes_supported).sum()) if episodes_supported.any() else None,
        "early": int((early & episodes_supported).sum()) if episodes_supported.any() else None,
        "median_delay_hours": time[hit & episodes_supported].median(),
        "mean_penalized_hours": penalty[episodes_supported].mean(),
    }


def summarize(blocks):
    summary, paired = [], []
    for key, data in blocks.groupby(KEYS, sort=False):
        spec = dict(zip(KEYS, key))
        for policy, records in data.groupby("policy"):
            summary.append({**spec, "policy": policy, **counts(records)})
        common = data.pivot(index=["unit", "day"], columns="policy", values="available").all(axis=1)
        for policy, records in data.groupby("policy"):
            common_records = records.loc[records.set_index(["unit", "day"]).index.isin(common.index[common])]
            paired.append({**spec, "policy": policy, **counts(common_records)})
    return pd.DataFrame(summary), pd.DataFrame(paired)


def fleet_budget(blocks):
    local = blocks.loc[blocks.channel.isin(CHANNELS) & blocks.q.eq(0.025) & blocks.truth.eq("normal")].copy()
    local["flag"] = local.first_alarm.notna().where(local.available)
    budget = []
    for key, rows in local.groupby(["building", "profile", "detector", "policy"], sort=False):
        flags = rows.pivot(index=["unit", "day"], columns="channel", values="flag").dropna()
        totals = flags.astype(int).sum(axis=1).droplevel("unit")
        budget.append(
            {
                **dict(zip(["building", "profile", "detector", "policy"], key)),
                "normal_total": len(rows) // 2,
                **rtu.row(totals),
                "alarms": int(totals.sum()) if len(totals) else None,
            }
        )
    return pd.DataFrame(budget)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=BASE / "input")
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    output = BASE / "results" / ("smoke" if args.smoke else "full")
    output.mkdir(parents=True, exist_ok=True)
    started = perf_counter()
    blocks, support, filters = [], [], {}
    for building in CHECKSUMS:
        dataset, days, duplicates = load(args.input / f"{building}.csv", building)
        grid = pd.date_range(days[0], days[-1] + pd.Timedelta(days=1), freq="h", inclusive="left")
        units = list(dataset.unit.unique())
        filters[building] = {
            "units": len(units),
            "duplicated_rows_excluded": duplicates,
            "first_day": str(days[0].date()),
            "last_day": str(days[-1].date()),
            "first_test_day": str(days[FIT_DAYS + SCALE_DAYS + BANK_DAYS].date()),
        }
        for unit in sorted(units)[:3] if args.smoke else sorted(units):
            frame = dataset.loc[dataset.unit.eq(unit)].set_index("start").reindex(grid)
            evaluate_unit(building, unit, frame, days, len(units), (blocks, support))
        if args.smoke:
            break
    result = pd.concat(blocks, ignore_index=True)
    summary, paired = summarize(result)
    summary.to_csv(output / "summary.csv", index=False)
    paired.to_csv(output / "paired.csv", index=False)
    fleet_budget(result).to_csv(output / "budget.csv", index=False)
    pd.DataFrame(support).to_csv(output / "support.csv", index=False)
    result.to_csv(output / "blocks.csv.gz", index=False, compression={"method": "gzip", "compresslevel": 1})
    info = json.dumps(
        {"buildings": filters, "elapsed_seconds": perf_counter() - started, "block_rows": len(result)}, indent=2
    )
    (output / "run.json").write_text(info + "\n", encoding="utf-8")
    print(info)


if __name__ == "__main__":
    main()

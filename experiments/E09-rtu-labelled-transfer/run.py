"""Verify fixed-horizon empirical ranks on the two labelled field RTUs."""

import argparse
import hashlib
import json
import sys
from pathlib import Path, PurePosixPath
from time import perf_counter
from zipfile import ZipFile

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from fleetcal.joint import JointScore
from fleetcal.period import PeriodCalibration

BASE = Path(__file__).resolve().parent
CHANNELS = ["cooling_split", "suction_2"]
RAW = ["RTU_RA_TEMP", "RTU_SA_TEMP", "RTU_REFG_SUCT_PRES_2", "RTU_OA_TEMP"]
PROFILES = ("constant", "hour", "outdoor")
SITES = {
    "Milford": {
        "normal": "Site1_Unfaulted.csv",
        "fault": "Site1_Staging_Fault.csv",
        "fit": ("2021-08-10", "2021-08-17"),
        "scale": ("2021-08-17", "2021-08-21"),
        "bank": ("2021-08-21", "2021-09-12"),
        "test": ("2021-09-12", "2021-09-30"),
        "fault_dates": ("2021-06-09", "2021-08-09"),
    },
    "Colchester": {
        "normal": "Site2_Unfaulted.csv",
        "fault": "Site2_Undercharged40.csv",
        "fit": ("2020-08-01", "2020-08-15"),
        "scale": ("2020-08-15", "2020-08-22"),
        "bank": ("2020-08-22", "2020-10-01"),
        "test": ("2021-06-01", "2021-10-01"),
        "fault_dates": ("2020-06-01", "2020-06-30"),
    },
}


def load(source, filename):
    (member,) = [m for m in source.namelist() if PurePosixPath(m).name == filename]
    with source.open(member) as data:
        header = pd.read_csv(data, nrows=0, encoding="utf-8-sig")
    (time_column,) = [col for col in header if col.strip().lower() in {"datetime", "date/time", "timestamp", "time"}]
    with source.open(member) as data:
        checksum = hashlib.file_digest(data, "sha256").hexdigest()
    with source.open(member) as data:
        raw = pd.read_csv(data, usecols=[time_column, *RAW], encoding="utf-8-sig")
    raw.index = pd.DatetimeIndex(pd.to_datetime(raw.pop(time_column), format="mixed"))
    raw = raw.sort_index(kind="stable")
    raw.index = raw.index.floor("min")
    raw = raw.loc[~raw.index.duplicated(keep="last")].astype(float)
    clean = raw.replace([np.inf, -np.inf], np.nan).dropna()
    measured = pd.DataFrame(
        {
            "cooling_split": clean["RTU_RA_TEMP"] - clean["RTU_SA_TEMP"],
            "suction_2": clean["RTU_REFG_SUCT_PRES_2"],
            "outdoor": clean["RTU_OA_TEMP"],
        },
    )
    batches = measured.resample("10min")
    usable = batches.size() >= 5
    return batches.median().where(usable, axis=0), checksum


def take(frame, ends):
    first, last = map(pd.Timestamp, ends)
    grid = pd.date_range(first, last, freq="10min", inclusive="left")
    return frame.reindex(grid)


class Profile:
    def __init__(self, fitting, kind):
        self.kind = kind
        fitting = fitting.dropna()
        self.center = fitting[CHANNELS].median().to_numpy()
        if len(fitting) < 30:
            raise ValueError("Too little training data for the frozen RTU profile")
        self.cuts = np.unique(np.quantile(fitting["outdoor"], [1 / 3, 2 / 3]))
        self.range = (fitting["outdoor"].min(), fitting["outdoor"].max())
        self.group_centers = {}
        keys = self.keys(fitting)
        for key in np.unique(keys):
            group = fitting.loc[keys == key]
            days = group.index.normalize().nunique()
            if len(group) >= 30 and (kind != "hour" or days >= 3):
                self.group_centers[key] = group[CHANNELS].median().to_numpy()
        residuals = self.errors(fitting)
        quartiles = np.quantile(residuals, [0.25, 0.75], axis=0)
        self.scale = np.maximum(quartiles[1] - quartiles[0], 0.2)

    def keys(self, frame):
        if self.kind == "hour":
            return frame.index.hour.to_numpy()
        if self.kind == "outdoor":
            return np.searchsorted(self.cuts, frame["outdoor"])
        return np.zeros(len(frame), dtype=int)

    def errors(self, frame):
        keys = self.keys(frame)
        center = np.broadcast_to(self.center, (len(frame), 2)).copy()
        for key, median in self.group_centers.items():
            center[keys == key] = median
        return frame[CHANNELS].to_numpy() - center


def score_paths(residuals, horizon, *, require_consecutive=True):
    errors = residuals.reshape(-1, horizon, 2)
    valid = np.isfinite(errors).all(axis=2)
    ewma = np.zeros((len(errors), 2))
    positive = ewma.copy()
    negative = ewma.copy()
    ewma_path, cusum_path, mean_path = (np.full_like(errors, np.nan) for _ in range(3))
    for tick in range(horizon):
        observed = valid[:, tick]
        values = errors[observed, tick]
        ewma[observed] = 0.75 * ewma[observed] + 0.25 * values
        positive[observed] = np.maximum(0, positive[observed] + values - 0.5)
        negative[observed] = np.maximum(0, negative[observed] - values - 0.5)
        if tick >= 5:
            complete = valid[:, tick - 5 : tick + 1].all(axis=1)
            usable = complete if require_consecutive else observed
            ewma_path[usable, tick] = np.abs(ewma[usable])
            cusum_path[usable, tick] = np.maximum(positive[usable], negative[usable])
            mean_path[complete, tick] = np.abs(errors[complete, tick - 5 : tick + 1].mean(axis=1))
    return {"ewma": ewma_path, "cusum": cusum_path, "mean_1h": mean_path}


def maxima(path):
    return np.where(np.isfinite(path), path, -np.inf).max(axis=1)


def covered(path):
    return np.isfinite(path).sum(axis=1) >= path.shape[1] * 0.75


def joint_paths(scale, *paths):
    with_coverage = covered(scale[:, :, 0])
    if not with_coverage.any():
        return [np.full(path.shape[:2], np.nan) for path in paths]
    scorer = JointScore(maxima(scale[with_coverage]), aggregation="max")
    result = []
    for path in paths:
        joint = np.full(path.shape[:2], np.nan)
        for row, block in enumerate(path):
            scorer.reset()
            for tick in np.flatnonzero(np.isfinite(block).all(axis=1)):
                joint[row, tick] = scorer.observe(block[tick])
        result.append(joint)
    return result


def replay(path, dates, calibration):
    qualified = covered(path)
    prefix = np.maximum.accumulate(np.where(np.isfinite(path), path, -np.inf), axis=1)
    above = (prefix > calibration.threshold) & (np.isfinite(path).cumsum(axis=1) >= calibration.minimum_observations)
    hit = above.any(axis=1)
    delay = (above.argmax(axis=1) + 1) * 10
    return pd.DataFrame(
        {
            "qualified": qualified,
            "tail": [calibration.tails(value)[0] if ok else np.nan for value, ok in zip(prefix[:, -1], qualified)],
            "alarm": pd.array(np.where(hit, 1, 0), dtype="Int64"),
            "delay_minutes": np.where(hit, delay, np.nan),
        },
        index=dates,
    )


def week_ci(values):
    if values.empty:
        return [np.nan] * 4
    weeks = (values.index - values.index.min()).days // 7
    grouped = values.groupby(weeks).agg(["sum", "size"])
    bounds = []
    for seed in (72100, 72101):
        draws = np.random.default_rng(seed).integers(0, len(grouped), size=(4000, len(grouped)))
        sums = grouped["sum"].to_numpy()[draws].sum(axis=1)
        counts = grouped["size"].to_numpy()[draws].sum(axis=1)
        bounds.extend(np.quantile(sums / counts, [0.025, 0.975]))
    return bounds


def row(stats):
    rates = {f"week_{k}": v for k, v in zip(["lo", "hi", "repl_lo", "repl_hi"], week_ci(stats))}
    return {"covered": len(stats), "alarms": int(stats.sum()), "rate": stats.mean(), **rates}


def evaluate(bank, normal, fault, dates, fault_dates, horizon, level):
    reference = maxima(bank[covered(bank)])
    cal = PeriodCalibration(reference, horizon=horizon, level=level, minimum_observations=int(horizon * 0.75))
    healthy = replay(normal, dates, cal)
    failed = replay(fault, fault_dates, cal)
    available = np.isfinite(cal.threshold)
    for table in (healthy, failed):
        table.loc[~table["qualified"] | (not available), "alarm"] = pd.NA
    flagged = failed.loc[failed["alarm"] == 1, "delay_minutes"]
    first_alarm = flagged.index[0] + pd.Timedelta(minutes=float(flagged.iloc[0])) if not flagged.empty else pd.NaT
    summary = {
        "bank_size": len(reference),
        "rank_floor": cal.minimum_tail,
        "threshold": cal.threshold,
        "threshold_available": available,
        "normal_slots": len(healthy),
        "normal_coverage": int(healthy["qualified"].sum()),
        "fault_slots": len(failed),
        "fault_coverage": int(failed["qualified"].sum()),
        "fault_flags": int(failed["alarm"].sum()) if available else None,
        "first_retrospective_alarm": first_alarm,
        "first_retrospective_elapsed_minutes": (first_alarm - fault_dates[0]).total_seconds() / 60,
    }
    summary.update(row(healthy["alarm"].dropna().astype(int)))
    if not available:
        summary["alarms"] = None
    return summary, healthy, failed


def run_profiles(frame, site, horizon, summary, trace, compare_group_detectors):
    frames = [frame[key] for key in ("scale", "bank", "test", "fault_dates")]
    dates = frames[2].index[::horizon]
    failure_dates = frames[3].index[::horizon]
    for kind in PROFILES:
        started = perf_counter()
        profile = Profile(frame["fit"], kind)
        outdoor = frames[2]["outdoor"].dropna()
        low, high = profile.range
        exterior = (~outdoor.between(low, high)).mean()
        scale, bank, healthy, faults = [score_paths(profile.errors(item) / profile.scale, horizon) for item in frames]
        group_detectors = tuple(healthy) if compare_group_detectors else ("ewma",)
        candidates = []
        for detector in group_detectors:
            group = joint_paths(scale[detector], bank[detector], healthy[detector], faults[detector])
            candidates.append((f"joint_{detector}", "group", *group))
        local_detectors = () if compare_group_detectors else tuple(healthy)
        for detector in local_detectors:
            for index, label in enumerate(CHANNELS):
                candidates.append(
                    (
                        detector,
                        label,
                        bank[detector][:, :, index],
                        healthy[detector][:, :, index],
                        faults[detector][:, :, index],
                    )
                )
        scoring_seconds = perf_counter() - started
        budget_flags = {detector: [] for detector in local_detectors}
        for detector, name, reference, normal, failed in candidates:
            base = {"site": site, "profile": kind, "detector": detector, "horizon_hours": horizon // 6}
            levels = (0.05,) if name == "group" else (0.05, 0.025)
            for level in levels:
                spec = {**base, "channel": name, "q": level}
                metrics, norm, fault = evaluate(reference, normal, failed, dates, failure_dates, horizon, level)
                if level == 0.025:
                    budget_flags[detector].append(norm["alarm"])
                summary.append(
                    {**spec, **metrics, "outside_weather_support": exterior, "scoring_seconds": scoring_seconds}
                )
                for kind_of_data, data in (("normal", norm), ("fault", fault)):
                    trace.append(data.rename_axis("start").reset_index().assign(**spec, label=kind_of_data))
        for detector, channels in budget_flags.items():
            # The two local indications share a budget of 0.05 per known-normal period.
            flags = pd.concat(channels, axis=1)
            totals = flags.dropna().sum(axis=1)
            if len(totals):
                summary.append(
                    {
                        "site": site,
                        "profile": kind,
                        "detector": detector,
                        "horizon_hours": horizon // 6,
                        "channel": "bonferroni_V",
                        "q": 0.05,
                        "threshold_available": True,
                        **row(totals),
                    }
                )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=BASE / "input" / "rtu.zip")
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--compare-group-detectors", action="store_true")
    args = parser.parse_args()
    mode = "smoke" if args.smoke else "full"
    output = BASE / "results" / (f"group-{mode}" if args.compare_group_detectors else mode)
    output.mkdir(parents=True, exist_ok=True)
    began = perf_counter()
    summary, trace, resolution = [], [], []
    checksums, load_seconds = {}, {}
    with ZipFile(args.archive) as source:
        for site, spec in SITES.items():
            started = perf_counter()
            normal, checksums[spec["normal"]] = load(source, spec["normal"])
            fault, checksums[spec["fault"]] = load(source, spec["fault"])
            frames = {
                key: take(normal if key != "fault_dates" else fault, spec[key])
                for key in ("fit", "scale", "bank", "test", "fault_dates")
            }
            load_seconds[site] = perf_counter() - started
            for hours in (6,) if args.smoke else (6, 24):
                run_profiles(frames, site, hours * 6, summary, trace, args.compare_group_detectors)
            complete = len(frames["bank"]) // (720 * 6)
            resolution.append(
                {"site": site, "max_possible_bank_720h": complete, "minimum_possible_rank_720h": 1 / (complete + 1)}
            )
            if args.smoke:
                break
    pd.DataFrame(summary).to_csv(output / "summary.csv", index=False)
    pd.concat(trace, ignore_index=True).to_csv(output / "blocks.csv", index=False)
    pd.DataFrame(resolution).to_csv(output / "resolution.csv", index=False)
    info = {"source_csv_sha256": checksums, "load_seconds": load_seconds, "total_seconds": perf_counter() - began}
    rendered = json.dumps(info, indent=2)
    (output / "run.json").write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()

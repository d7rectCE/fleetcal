"""Compare telemetry and operational log criteria for fixed wind-farm horizons."""

import argparse
import json
import platform
import sys
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd
from events import E03, MISSING, NANO_HOUR, collect, event_roles, interpret

ROOT = Path(__file__).resolve().parent
EXPERIMENTS = ROOT.parent
sys.path.insert(0, str(EXPERIMENTS / "E20-calibrated-early-release"))
from schedule import evaluate, prefix

sys.path.insert(0, str(EXPERIMENTS / "E09-rtu-labelled-transfer"))
from run import score_paths

HORIZONS = (24, 168, 720)
POLICIES = ("telemetry", "no_forced", "mains60", "mains100")
CAPACITY_POLICIES = ("no_stop_1h", "no_stop_6h")
REGIMES = ("no_forced", "mains60")
SEEDS = (72100, 72101)
REPEATS = 4000
PREDICTION = "prediction_healthy_soft_ridge_spline"
HOURS = pd.date_range("2020-01-01", "2023-01-01", freq="h", inclusive="left", tz="UTC").as_unit("ns").asi8
TEST_INDEX = int(np.searchsorted(HOURS, pd.Timestamp("2022-01-01", tz="UTC").value))


def residual(farm, turbine):
    path = E03 / "results" / f"{farm}_{turbine:02d}.csv.gz"
    raw = pd.read_csv(path, usecols=["utc_hour", "power_pu", PREDICTION, "healthy_strict"], parse_dates=["utc_hour"])
    values = raw.power_pu - raw[PREDICTION]
    train = values[raw.utc_hour.dt.year.eq(2019) & raw.healthy_strict].dropna().to_numpy()
    if len(train) < 512:
        raise ValueError(f"{farm} {turbine}: insufficient 2019 observations")
    center = np.median(train)
    lo, hi = np.quantile(train, [0.25, 0.75])
    post_fit = raw.utc_hour.dt.year.ge(2020).to_numpy()
    if not np.array_equal(raw.utc_hour[post_fit].array.as_unit("ns").asi8, HOURS):
        raise ValueError(f"{farm} {turbine}: invalid hourly grid")
    return (values[post_fit].to_numpy() - center) / max(0.01, hi - lo), len(train)


def windows(horizon):
    bank = np.arange(0, TEST_INDEX - horizon + 1, horizon)
    test = np.arange(TEST_INDEX, len(HOURS) - horizon + 1, horizon)
    starts = np.concatenate((bank, test))
    return starts[:, None] + np.arange(horizon), HOURS[starts], slice(0, len(bank)), slice(len(bank), None)


def regimes(finite, mains, touched):
    any_forced = touched.any(axis=1)
    generation = mains.mean(axis=1)
    coverage = finite.mean(axis=1)
    telemetry = coverage >= 0.60
    no_forced = telemetry & ~any_forced
    return {
        "telemetry": telemetry,
        "no_forced": no_forced,
        "mains60": no_forced & (generation >= 0.60),
        "mains100": no_forced & (generation == 1) & (coverage == 1),
    }


def unit_grid(signal, mains, touched, stops, longer, horizon, indices, starts):
    values = signal[indices]
    finite = np.isfinite(values)
    roles = regimes(finite, mains[indices], touched[indices])
    for label in CAPACITY_POLICIES:
        roles[label] = roles["telemetry"] & ~longer[label][indices].any(axis=1)
    event = event_roles(starts, horizon, stops)
    duplicate = np.column_stack((values.ravel(), values.ravel()))
    paths = {name: path[:, :, 0] for name, path in score_paths(duplicate, horizon).items()}
    return roles, event, paths


def joint_grid(grids):
    roles = {name: np.logical_and.reduce([grid[0][name] for grid in grids]) for name in (*POLICIES, *CAPACITY_POLICIES)}
    beginnings, endings, overlaps = (np.stack(rows) for rows in zip(*(grid[1] for grid in grids), strict=True))
    chosen = beginnings.argmin(axis=0)
    span = np.arange(len(chosen))
    carry = overlaps.any(axis=0)
    event = np.where(carry, MISSING, beginnings[chosen, span]), np.where(carry, MISSING, endings[chosen, span]), carry
    paths = {name: np.maximum.reduce([grid[2][name] for grid in grids]) for name in grids[0][2]}
    return roles, event, paths


def decisions(farm, unit, horizon, size, scope, grid, calendar):
    starts, bank, test = calendar
    roles, event, paths = grid
    opening, closing, carry = (column[test] for column in event)
    listed = opening != MISSING
    test_flags = {name: roles[name][test] for name in POLICIES}
    levels = (0.05,) if scope == "group" else (0.05, 0.05 / size)
    for name, raw in paths.items():
        detector = "mean_6h" if name == "mean_1h" else name
        path = prefix(raw, 5, 0.75)
        present = np.isfinite(path).any(axis=1)
        test_times = starts[test, None] + np.arange(1, horizon + 1) * NANO_HOUR
        admissible = np.isfinite(path[test])
        eligible_time = (
            admissible
            & listed[:, None]
            & (test_times >= opening[:, None] - 24 * NANO_HOUR)
            & (test_times < closing[:, None])
        ).any(axis=1)
        for policy in POLICIES:
            selected = roles[policy][bank] & present[bank]
            references = path[bank][selected]
            for q in levels:
                available, hour, cutoff, usable = evaluate(references, path[test], q)
                flag = hour > 0
                issue = starts[test] + hour * NANO_HOUR
                before = flag & listed & (issue >= opening - 24 * NANO_HOUR) & (issue < opening)
                during = flag & listed & (issue >= opening) & (issue < closing)
                timely = before | during
                yield pd.DataFrame(
                    {
                        "farm": farm,
                        "unit": unit,
                        "scope": scope,
                        "size": size,
                        "horizon": horizon,
                        "detector": detector,
                        "policy": policy,
                        "q": q,
                        "period": np.arange(len(hour)),
                        "start_ns": starts[test],
                        **{f"test_{key}": value for key, value in test_flags.items()},
                        "path_present": present[test],
                        "bank": int(selected.sum()),
                        "bank_with_path": usable,
                        "cutoff": cutoff,
                        "available": available,
                        "flag": flag,
                        "hour": hour,
                        "listed": listed,
                        "eligible_time": eligible_time,
                        "carry_in": carry,
                        "event_start_ns": opening,
                        "event_end_ns": closing,
                        "before": before,
                        "during": during,
                        "early": flag & listed & (issue < opening - 24 * NANO_HOUR),
                        "late": flag & listed & (issue >= closing),
                        "timely": timely,
                        "delta_hours": np.where(timely, (issue - np.where(listed, opening, issue)) / NANO_HOUR, np.nan),
                    }
                )


def bootstrap(frame, denominator, numerator, horizon):
    width = int(np.ceil(720 / horizon))
    aggregate = frame.assign(cluster=frame.period // width, n=denominator, hits=numerator)
    counts = aggregate.groupby("cluster")[["n", "hits"]].sum().to_numpy()
    n = len(counts)
    if n < 4 or not counts[:, 0].any():
        return json.dumps([[None, None], [None, None]])
    endpoints = []
    for seed in SEEDS:
        sampled = counts[np.random.default_rng(seed).integers(n, size=(REPEATS, n))].sum(axis=1)
        sampled = sampled[sampled[:, 0] > 0]
        endpoints.append(
            np.quantile(sampled[:, 1] / sampled[:, 0], [0.025, 0.975]).tolist() if len(sampled) else [None, None]
        )
    return json.dumps(endpoints)


def comparisons(data):
    keys = ["farm", "scope", "horizon", "detector", "q"]
    rows = []
    for key, records in data.groupby(keys):
        base = records.loc[records.policy.eq("telemetry")].set_index(["unit", "period"])
        for policy in POLICIES:
            part = records.loc[records.policy.eq(policy)].set_index(["unit", "period"], drop=False)
            common = part.available & base.available
            events = common & part.listed
            saved = events & part.timely & base.timely
            for regime in REGIMES:
                normal = part[f"test_{regime}"]
                eligible = common & normal
                flag = eligible & part.flag
                base_flag = eligible & base.flag
                own = part.available & normal
                rows.append(
                    {
                        **dict(zip(keys, key, strict=True)),
                        "policy": policy,
                        "test_regime": regime,
                        "normal_total": int(normal.sum()),
                        "normal_baseline": int((normal & base.available).sum()),
                        "normal_own": int(own.sum()),
                        "normal_own_flags": int((own & part.flag).sum()),
                        "normal_common": int(eligible.sum()),
                        "baseline_flags": int(base_flag.sum()),
                        "variant_flags": int(flag.sum()),
                        "variant_intervals": bootstrap(part, eligible, flag, key[2]),
                        "listed_total": int(part.listed.sum()),
                        "listed_common": int(events.sum()),
                        "baseline_timely": int((events & base.timely).sum()),
                        "variant_timely": int((events & part.timely).sum()),
                        "retained": int(saved.sum()),
                        "warnings_before": int((events & part.before).sum()),
                        "during": int((events & part.during).sum()),
                        "early": int((events & part.early).sum()),
                        "late": int((events & part.late).sum()),
                        "median_delta": (part.delta_hours - base.delta_hours)[saved].median(),
                    }
                )
    return pd.DataFrame(rows)


def budget(data):
    selected = data[data.scope.eq("local") & (data.q < 0.05)]
    rows = []
    keys = ["farm", "horizon", "detector", "policy"]
    for key, records in selected.groupby(keys):
        for regime in REGIMES:
            by_block = records.groupby("period", as_index=False).agg(
                normal=(f"test_{regime}", "all"), ready=("available", "all"), flags=("flag", "sum")
            )
            test = by_block[by_block.normal]
            restricted = test[test.ready]
            rows.append(
                {
                    **dict(zip(keys, key, strict=True)),
                    "test_regime": regime,
                    "periods": len(test),
                    "joint_available": len(restricted),
                    "flags": int(test["flags"].sum()),
                    "flags_joint": int(restricted["flags"].sum()),
                    "covered_mean": float(restricted["flags"].mean()),
                }
            )
    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    farms = json.loads((E03 / "archives.json").read_text(encoding="utf-8"))
    outputs, audit, sensitivity = [], [], []
    read = fit = compute = 0.0
    for farm, info in farms.items():
        turbines = info["turbines"][:3] if args.smoke else info["turbines"]
        size = len(info["turbines"])
        inputs = []
        for turbine in turbines:
            began = perf_counter()
            raw = collect(farm, turbine, info["files"])
            generation, forced, physical, longer, provenance = interpret(raw, HOURS)
            read += perf_counter() - began
            began = perf_counter()
            signal, fit_values = residual(farm, turbine)
            fit += perf_counter() - began
            audit.append({"farm": farm, "unit": f"{turbine:02d}", "fit_hours": fit_values, **provenance})
            inputs.append((signal, generation, forced, physical, longer))
        began = perf_counter()
        for horizon in HORIZONS:
            indices, starts, bank, test = windows(horizon)
            calendar = starts, bank, test
            grids = [unit_grid(*data, horizon, indices, starts) for data in inputs]
            for turbine, grid in zip(turbines, grids, strict=True):
                outputs.extend(decisions(farm, f"{turbine:02d}", horizon, size, "local", grid, calendar))
            combined = joint_grid(grids)
            outputs.extend(decisions(farm, "joint", horizon, size, "group", combined, calendar))
            if horizon == 720:
                for name, grid in zip([*(f"{t:02d}" for t in turbines), "joint"], [*grids, combined], strict=True):
                    present = np.isfinite(prefix(grid[2]["cusum"], 5, 0.75)).any(axis=1)
                    for policy in ("no_forced", *CAPACITY_POLICIES):
                        suitable = grid[0][policy] & present
                        sensitivity.append(
                            {
                                "farm": farm,
                                "unit": name,
                                "policy": policy,
                                "bank_windows": int(suitable[bank].sum()),
                                "test_windows": int(suitable[test].sum()),
                            }
                        )
        compute += perf_counter() - began
    data = pd.concat(outputs, ignore_index=True)
    paired, fleet = comparisons(data), budget(data)
    sizes = data.groupby(["farm", "unit", "scope", "horizon", "detector", "policy"], as_index=False).bank.first()
    timing = {
        "rows": len(data),
        "read_logs": read,
        "read_and_fit": fit,
        "score_and_replay": compute,
        "python": platform.python_version(),
    }
    if not args.smoke:
        dest = ROOT / "results"
        dest.mkdir(parents=True, exist_ok=True)
        for name, frame in {
            "decisions.csv.gz": data,
            "counts.csv": sizes,
            "paired.csv": paired,
            "budget.csv": fleet,
            "log_audit.csv": pd.DataFrame(audit),
            "duration_capacity.csv": pd.DataFrame(sensitivity),
        }.items():
            frame.to_csv(dest / name, index=False)
        (dest / "runtime.json").write_text(json.dumps(timing, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(timing))


if __name__ == "__main__":
    main()

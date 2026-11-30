"""Check chronological loss monitoring on workday bike demand forecasts."""

import argparse
import hashlib
import json
from collections import deque
from pathlib import Path
from zipfile import ZipFile

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from fleetcal import LossPathPolicy

HERE = Path(__file__).resolve().parent
FILE = HERE / "input" / "uci-275.zip"
SHA = "b70182d0d0508e9abbb79306ce5c0cec34869000f8220175ac83d11dbe845401"
NAMES = ("casual", "registered")
WEATHER = ("temp", "hum", "windspeed")
MINIMUM = 18
DELTA = np.array((2.0, 10.0))
LEVEL = 0.025
SEEDS = (77801, 77802)


def load():
    with FILE.open("rb") as handle:
        if hashlib.file_digest(handle, "sha256").hexdigest() != SHA:
            raise ValueError("Unexpected UCI archive SHA-256")
    with ZipFile(FILE) as source, source.open("hour.csv") as data:
        frame = pd.read_csv(data, parse_dates=["dteday"])
    clock = pd.date_range("2011-01-01", "2012-12-31", freq="D")
    grouped = frame.groupby("dteday")
    calendar_fields = ["workingday", "holiday"]
    if len(frame) != 17379 or grouped[calendar_fields].nunique().max().max() != 1:
        raise ValueError("Unexpected archive date grid")
    calendar = grouped[calendar_fields].first().reindex(clock)
    if calendar.isna().any().any():
        raise ValueError("Calendar labels are required for every day")
    grid = pd.MultiIndex.from_product([clock, range(24)], names=["dteday", "hr"])
    values = frame.set_index(["dteday", "hr"]).reindex(grid)
    target = values[list(NAMES)].to_numpy().reshape(-1, 24, 2)
    weather = values[list(WEATHER)].to_numpy().reshape(-1, 24, 3)
    return clock, calendar, target, weather


def scale_input(target, workday):
    known = np.isfinite(target).all(axis=2)
    daily = np.divide(
        np.nansum(target, axis=1),
        known.sum(axis=1, keepdims=True),
        out=np.full((len(target), 2), np.nan),
        where=known.sum(axis=1, keepdims=True) >= MINIMUM,
    )
    scales = np.full_like(daily, np.nan)
    history = deque(maxlen=7)
    for i, day in enumerate(daily):
        if len(history) >= 3:
            scales[i] = np.median(history, axis=0)
        if workday[i] and np.isfinite(day).all():
            history.append(day)
    return scales


def forecast(clock, target, weather, workday):
    available_weather = np.isfinite(weather).all(axis=2).sum(axis=1)
    climate = np.divide(
        np.nansum(weather, axis=1),
        available_weather[:, None],
        out=np.full((len(clock), 3), np.nan),
        where=available_weather[:, None] >= MINIMUM,
    )
    year_length = np.where(clock.is_leap_year, 366, 365)
    angle = 2 * np.pi * (clock.day_of_year.to_numpy() - 1) / year_length
    covariates = np.column_stack([np.sin(angle), np.cos(angle), np.vstack([np.full(3, np.nan), climate[:-1]])])
    scales = scale_input(target, workday)
    usable = np.isfinite(covariates).all(axis=1) & np.isfinite(scales).all(axis=1)
    train_days = (clock.year == 2011) & workday & usable
    features = covariates[train_days]
    center = features.mean(axis=0)
    spread = np.maximum(features.std(axis=0), 1e-6)
    design = np.column_stack([np.ones(len(covariates)), (covariates - center) / spread])
    target_log = np.log1p(target) - np.log1p(scales[:, None, :])
    estimates = np.full_like(target, np.nan)
    penalty = np.diag([0, 10, 10, 10, 10, 10])
    for hour in range(24):
        selected = train_days & np.isfinite(target[:, hour]).all(axis=1)
        sample = design[selected]
        params = np.linalg.solve(sample.T @ sample + penalty, sample.T @ target_log[selected, hour])
        estimates[usable, hour] = np.maximum(0, np.expm1(design[usable] @ params + np.log1p(scales[usable])))
    return estimates, train_days


def losses(values):
    return (float(value) if np.isfinite(value) else None for value in values)


def evaluate(calibration, row):
    monitor = calibration.start_period()
    for loss in losses(row):
        monitor.observe(loss)
    return monitor.result().alarm_at or 0


def calibration_replay(policy, bank, level, test, smoke):
    rule = policy.calibrate((losses(path) for path in bank), level=level)
    held = np.array([evaluate(rule, path) for path in test])
    alternatives = np.arange(len(bank))
    null = []
    for i, target in enumerate(bank[:3] if smoke else bank):
        local = policy.calibrate((losses(path) for path in bank[alternatives != i]), level=level)
        null.append(evaluate(local, target))
    return held, np.array(null), rule.period.threshold


def interval(normal_ticks, alerts, dates):
    units = (dates[normal_ticks] - dates[0]).days // 7
    rows = pd.DataFrame({"week": units, "addresses": (alerts[normal_ticks] > 0).sum(axis=1)})
    clusters = rows.groupby("week").addresses.agg(["size", "sum"]).to_numpy()
    if len(clusters) < 4:
        return []
    outcomes = []
    for seed in SEEDS:
        sample = np.random.default_rng(seed).integers(0, len(clusters), size=(4000, len(clusters)))
        results = clusters[sample].sum(axis=1)
        outcomes.append(np.quantile(results[:, 1] / results[:, 0], (0.025, 0.975)).tolist())
    return outcomes


def summary(roles, error, dates, decisions, covered, threshold):
    reports = {}
    for quarter in (3, 4):
        q = (dates.year == 2012) & (dates.quarter == quarter)
        normal = q & covered & (roles == "workday")
        weekend = q & covered & (roles == "weekend")
        table = {"normal": int(normal.sum()), "weekend": int(weekend.sum()), "roles": {}}
        for role in ("workday", "weekend", "holiday"):
            selected = q & (roles == role)
            table["roles"][role] = [int(selected.sum()), int(np.count_nonzero(selected & covered))]
        for mode, alerts in decisions.items():
            models = []
            for i, name in enumerate(NAMES):
                targets = weekend & (error[:, i] >= threshold[i])
                hits = targets & (alerts[:, i] > 0)
                times = alerts[hits, i]
                models.append(
                    {
                        "model": name,
                        "false": int((alerts[normal, i] > 0).sum()),
                        "holiday_alerts": int((alerts[q & covered & (roles == "holiday"), i] > 0).sum()),
                        "targets": int(targets.sum()),
                        "hits": len(times),
                        "median_hour": float(np.median(times)) if len(times) else None,
                        "mean_normal": float(np.mean(error[normal, i])) if normal.any() else None,
                        "mean_weekend": float(np.mean(error[weekend, i])) if weekend.any() else None,
                    }
                )
            table[mode] = {
                "models": models,
                "interval": interval(np.flatnonzero(normal), alerts, dates),
                "go": (
                    table["normal"] >= 39
                    and 20 * sum(row["false"] for row in models) <= table["normal"]
                    and all(
                        40 * row["false"] <= table["normal"]
                        and row["targets"] >= 12
                        and 5 * row["hits"] >= 3 * row["targets"]
                        for row in models
                    )
                ),
            }
        reports[str(quarter)] = table
    return reports


def chart(result, path):
    fig, axes = plt.subplots(1, 2, figsize=(8.9, 3.5), layout="constrained")
    for i, row in enumerate(result["quarters"].values()):
        for j, mode in enumerate(("live", "end")):
            for k, model in enumerate(row[mode]["models"]):
                x = i * 2 + k + j * 0.13
                label = ("Поточно", "На закрытии")[j] if i == 0 and k == 0 else None
                if model["targets"]:
                    axes[0].scatter(x, model["hits"] / model["targets"], label=label, color=f"C{j}")
                if row["normal"]:
                    axes[1].scatter(x, model["false"] / row["normal"], color=f"C{j}")
    axes[0].axhline(0.60, color="0.4", linestyle="--")
    axes[0].set(ylabel="Доля целевых выпусков", ylim=(-0.03, 1.06))
    handles, _ = axes[0].get_legend_handles_labels()
    if handles:
        axes[0].legend()
    axes[1].axhline(0.025, color="0.4", linestyle="--")
    axes[1].set_ylabel("Ложные адреса за рабочие сутки")
    for axis in axes:
        axis.set_xticks([0, 1, 2, 3], ["casual", "reg.", "casual", "reg."])
        axis.set_xlabel("III и IV кварталы 2012")
        axis.grid(axis="y", alpha=0.25)
    fig.savefig(path, dpi=160)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    dates, calendar, target, weather = load()
    workdays = calendar.workingday.eq(1).to_numpy()
    roles = np.select([calendar.holiday.eq(1), workdays], ["holiday", "workday"], default="weekend")
    predictions, trained = forecast(dates, target, weather, workdays)
    abs_loss = np.abs(predictions - target)
    availability = np.isfinite(abs_loss).all(axis=2).sum(axis=1)
    covered = availability >= MINIMUM
    bank = np.flatnonzero(covered & workdays & (dates.year == 2012) & (dates.month < 7))
    test = np.flatnonzero((dates.year == 2012) & (dates.month >= 7))
    if args.smoke:
        test = test[:3]
        altered = target.copy()
        altered[test[1] :] *= 5
        updated, _ = forecast(dates, altered, weather, workdays)
        assert np.array_equal(predictions[: test[1] + 1], updated[: test[1] + 1], equal_nan=True)
    if len(bank) < 39:
        raise ValueError("Too few reference workdays")
    mean_loss = np.divide(
        np.nansum(abs_loss, axis=1),
        availability[:, None],
        out=np.full((len(dates), 2), np.nan),
        where=availability[:, None] > 0,
    )
    baseline = np.median(mean_loss[bank], axis=0)
    effect = np.maximum(1.5 * baseline, baseline + DELTA)
    decisions = {}
    data = {}
    limits = {}
    for mode, ticks, minimum in (("live", range(1, 25), 6), ("end", (24,), 18)):
        policy = LossPathPolicy(24, ticks, minimum_targets=minimum)
        output = np.zeros((len(dates), 2), dtype=int)
        thresholds, false_roles = [], []
        for model in range(2):
            evaluated, exact, cutoff = calibration_replay(
                policy, abs_loss[bank, :, model], LEVEL, abs_loss[test, :, model], args.smoke
            )
            output[test, model] = evaluated
            thresholds.append(cutoff)
            false_roles.append(int(np.count_nonzero(exact)))
            data[f"{mode}_reference_releases_{model}"] = exact
        limits[mode] = {"thresholds": thresholds, "finite_false": false_roles}
        decisions[mode] = output
    result = {
        "train_days": int(np.count_nonzero(trained)),
        "reference_days": len(bank),
        "reference_median_mae": baseline.tolist(),
        "target": effect.tolist(),
        "decisions": limits,
    }
    if not args.smoke:
        result["quarters"] = summary(roles, mean_loss, dates, decisions, covered, effect)
        output = HERE / "results"
        output.mkdir(exist_ok=True)
        (output / "summary.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        np.savez_compressed(
            output / "paths.npz",
            dates=dates.to_numpy(),
            bank=bank,
            test=test,
            roles=roles,
            losses=abs_loss,
            forecasts=predictions,
            targets=target,
            **decisions,
            **data,
        )
        chart(result, output / "comparison.png")
    print(json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()

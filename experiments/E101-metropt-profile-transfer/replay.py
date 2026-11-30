"""Test a frozen conditional loss profile and a full-hour address rank on MetroPT."""

import argparse
import json
import platform
import runpy
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
E100 = runpy.run_path(str(HERE.parent / "E100-metropt-deadline-window" / "replay.py"))
E99, E71 = E100["E99"], E100["E71"]
E51 = E99["E51"]
BINS, STEP = E99["BINS"], E99["STEP"]
WINDOW = E100["WINDOW"]
HOUR = pd.Timedelta(hours=1)
GUARD = pd.Timedelta(days=1)
REVIEWS = ("minute", "five_minutes", "end")
DEADLINES = (10, 30)
OIL = 1


def read_archive(year):
    if year == 2020:
        source = runpy.run_path(str(HERE.parent / "E32-metropt3-transfer" / "replay_2020.py"))
        values, mode, ticks, _ = source["load"]()
        hours = ticks[::BINS]
        events = source["EVENTS"]
        boundaries = (source["FIT_END"], source["BANK_START"], source["TEST_START"], source["TEST_START"])
        return hours, ticks, events, values[:, :2], mode, boundaries

    hours, events, values = E71["load"]()
    ticks = pd.date_range(hours[0], periods=len(values), freq=STEP)
    with np.load(E71["SOURCE"] / "telemetry-10s.npz", allow_pickle=False) as source:
        mode = source["mode"][: len(values)]
    boundaries = (E99["FIT"], pd.Timestamp("2022-02-01"), E71["BANK_END"], E71["TEST_START"])
    return hours, ticks, events, values, mode, boundaries


def phase_error(values, mode, ticks, fit_end):
    age, _ = E51["phases"](mode)
    residuals = np.full_like(values, np.nan)
    keys = E51["PROFILES"]["phase"]
    sizes = []
    for address, values_at_address in enumerate(values.T):
        table = E51["frame_for"](values_at_address, mode, age, ticks)
        training = table[(table.time < fit_end) & table.delta.notna()]
        fit = E51["fit_profile"](training, keys)
        center = table.join(fit.center, on=keys).center
        residuals[1:, address] = np.abs(table.delta - center.fillna(0))
        sizes.append(len(fit))
    return residuals, sizes


def raw_paths(error, mode):
    rolling = E100["rolling_minutes"](error)
    bins = error.reshape(-1, BINS, 2)
    close = np.arange(6, BINS + 1, 6)
    prefix = np.cumsum(bins, axis=1)[:, close - 1] / close[None, :, None]
    # The context comes from the bin just before the ten-minute window.
    bin_id = np.arange(6, len(mode) + 1, 6) - WINDOW - 1
    regime = np.full(len(bin_id), -1, dtype=mode.dtype)
    available = bin_id >= 0
    regime[available] = mode[bin_id[available]]
    clock = np.broadcast_to(np.arange(60) // 5, rolling.shape[:2])
    return prefix, rolling, clock, regime.reshape(rolling.shape[:2])


def profiles(data, group, days, keys):
    pooled_center, pooled_tail = np.quantile(data.reshape(-1, 2), (0.5, 0.9), axis=0)
    pooled_scale = np.maximum(pooled_tail - pooled_center, 1e-12)
    shape = {"pooled": np.stack((pooled_center, pooled_scale)).tolist(), "groups": {}}
    for key in keys:
        mask = group == key
        if mask.sum() >= 120 and len(np.unique(days[mask.any(axis=1)])) >= 5:
            center, tail = np.quantile(data[mask], (0.5, 0.9), axis=0)
            scale = np.maximum(tail - center, pooled_scale / 4).clip(min=1e-12)
            shape["groups"][int(key)] = np.stack((center, scale)).tolist()
    return shape


def transform(data, group, profile):
    center, scale = np.asarray(profile["pooled"])
    score = (data - center) / scale
    for key, (center, scale) in profile["groups"].items():
        mask = group == key
        score[mask] = (data[mask] - center) / scale
    return score


def role_masks(hours, events, complete, bounds):
    fit_end, bank_start, bank_end, test_start = bounds
    normal = np.ones(len(hours), dtype=bool)
    for begin, end in events:
        normal &= (hours + HOUR <= begin - GUARD) | (hours >= end + GUARD)
    usable = normal & complete
    return (
        np.flatnonzero(usable & (hours > fit_end) & (hours < bank_start)),
        np.flatnonzero(usable & (hours > bank_start) & (hours < bank_end)),
        np.flatnonzero(usable & (hours > test_start)),
    )


def measured_targets(error, ticks, events, baseline):
    rows = []
    for onset, end in events:
        row = {}
        for j, deadline in enumerate(DEADLINES):
            until = onset + pd.Timedelta(minutes=deadline)
            first = ticks.searchsorted(onset)
            after = ticks.searchsorted(until)
            mae = error[first:after].mean(axis=0) if until <= end else np.full(2, np.nan)
            row[deadline] = {"mae": E99["finite_list"](mae), "target": (mae >= baseline[j]).tolist()}
        rows.append(row)
    return rows


def events_with_releases(hours, alerts, events, targets):
    clock = hours.to_numpy()[:, None] + alerts * np.timedelta64(1, "m")
    rows = []
    for (onset, end), raw in zip(events, targets, strict=True):
        row = {"start": onset.isoformat(), "end": end.isoformat(), "deadlines": {}}
        for deadline, result in raw.items():
            until = min(onset + pd.Timedelta(minutes=deadline), end)
            scope = (hours < until) & (hours + HOUR > onset)
            begin = onset.to_datetime64()
            live = (alerts > 0) & (clock > begin) & (clock <= until.to_datetime64())
            delay = np.where(live, (clock - begin) / np.timedelta64(1, "m"), np.inf).min(axis=0)
            early = scope[:, None] & (alerts > 0) & (clock <= begin)
            row["deadlines"][deadline] = {
                **result,
                "delay": E99["finite_list"](delay),
                "early": early.any(axis=0).tolist(),
            }
        rows.append(row)
    return rows


def fit_rank(score, bank, minutes, measured_neighbors):
    reference = score[bank]
    maxima = reference.max(axis=1)
    assert np.isfinite(maxima).all()
    cutoff = np.array([E99["threshold"](v) for v in maxima.T])
    releases = E99["first_release"](score, cutoff, minutes)
    finite = []
    for role, path in enumerate(reference):
        others = np.delete(maxima, role, axis=0)
        limits = np.array([E99["threshold"](v) for v in others.T])
        own = E99["first_release"](path, limits, minutes)
        for address in (0, 1):
            mixed = path.copy()
            mixed[:, 1 - address] = measured_neighbors[role % len(measured_neighbors), :, 1 - address]
            assert E99["first_release"](mixed, limits, minutes)[address] == own[address]
        finite.append(own)
    finite = np.asarray(finite)
    assert np.all((finite > 0).sum(axis=0) <= len(bank) // 40)
    return cutoff, releases, finite


def calculate(year):
    hours, ticks, physical, values, mode, boundaries = read_archive(year)
    error, fits = phase_error(values, mode, ticks, boundaries[0])
    if year == 2022:
        existing, _, _ = E99["errors"](values, mode, ticks)
        np.testing.assert_array_equal(error, existing[:, 1])
    prefix, window, clock_group, mode_group = raw_paths(error, mode)
    complete = np.isfinite(window).all(axis=(1, 2)) & np.isfinite(prefix).all(axis=(1, 2))
    dev, bank, test = role_masks(hours, physical, complete, boundaries)
    if min(len(dev), len(bank), len(test)) < 40:
        raise ValueError("Fewer than 40 complete hours in a necessary role")
    shape = {
        "clock": profiles(window[dev], clock_group[dev], hours[dev].normalize(), range(12)),
        "regime": profiles(window[dev], mode_group[dev], hours[dev].normalize(), range(4)),
    }
    paths = {
        "prefix": prefix,
        "rolling": window,
        "clock": transform(window, clock_group, shape["clock"]),
        "regime": transform(window, mode_group, shape["regime"]),
    }
    baseline = np.median(prefix[bank][:, np.asarray(DEADLINES) - 1], axis=0)
    target_min = np.maximum(1.5 * baseline, baseline + E71["DELTA"])
    targets = measured_targets(error, ticks, physical, target_min)
    event_hours = hours.get_indexer(pd.DatetimeIndex([begin.floor("h") for begin, _ in physical]))
    assert (event_hours >= 0).all()
    arrays = {"hours": hours.to_numpy(dtype="datetime64[s]"), "profile": dev, "bank": bank, "test": test}
    schedules = {}
    for cadence in REVIEWS:
        minutes = E99["CLOCKS"][cadence]
        variants = {}
        for name in ("prefix",) if cadence == "end" else paths:
            selected = paths[name][:, minutes - 1]
            cutoff, releases, finite = fit_rank(selected, bank, minutes, selected[event_hours])
            false = releases[test]
            variants[name] = {
                "cutoff": cutoff.tolist(),
                "test_false": (false > 0).sum(axis=0).tolist(),
                "finite_false": (finite > 0).sum(axis=0).tolist(),
                "week_intervals": E99["intervals"](hours[test], false),
                "events": events_with_releases(hours, releases, physical, targets),
            }
            arrays[f"{cadence}_{name}_release"] = releases
            arrays[f"{cadence}_{name}_finite"] = finite
        schedules[cadence] = variants
    return {
        "role_sizes": [len(dev), len(bank), len(test)],
        "forecast_cells": fits,
        "profiles": shape,
        "target_min": target_min.tolist(),
        "schedules": schedules,
    }, arrays


def primary_result(dataset):
    _, _, size = dataset["role_sizes"]
    variants = dataset["schedules"]["minute"]
    main = variants["clock"]
    raw = variants["rolling"]
    actual = [row["deadlines"][10] for row in main["events"]]
    base = [row["deadlines"][10] for row in raw["events"]]
    qualified = [j for j, row in enumerate(actual) if row["target"][OIL]]
    hits = sum(actual[j]["delay"][OIL] is not None for j in qualified)
    baseline_hits = sum(base[j]["delay"][OIL] is not None for j in qualified)
    no_higher_cost = all(a <= b for a, b in zip(main["test_false"], raw["test_false"], strict=True))
    rate_pass = all(40 * count <= size for count in main["test_false"])
    passes = len(qualified) >= 2 and 5 * hits >= 4 * len(qualified) and rate_pass
    return {
        "targets": len(qualified),
        "hits": hits,
        "raw_hits": baseline_hits,
        "frequency_passes": rate_pass,
        "no_higher_cost": no_higher_cost,
        "joint_mechanistic_passes": (passes and hits > baseline_hits and no_higher_cost)
        if len(qualified) >= 2
        else None,
    }


def plot(summary, path):
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 3.8), layout="constrained", sharey=True)
    x = np.arange(4)
    for ax, (year, data) in zip(axes, summary["years"].items(), strict=True):
        n = data["role_sizes"][2]
        for j, row in enumerate(data["schedules"]["minute"].values()):
            ax.bar(x[j] + np.array([-0.16, 0.16]), np.array(row["test_false"]) / n, width=0.30, color=["C0", "C1"])
        ax.axhline(0.025, color="0.45", linestyle="--")
        ax.set_title(year)
        ax.set_xticks(x, ["С начала\nчаса", "Скользящее\nокно", "Фаза\nчаса", "Режим\nкомпрессора"], fontsize=9)
    axes[0].set_ylabel("Ложных адресов за час")
    axes[1].legend(handles=[plt.Rectangle((0, 0), 1, 1, color=c) for c in ("C0", "C1")], labels=["TP3", "Масло"])
    fig.savefig(path, dpi=145)
    plt.close(fig)


def smoke():
    hours = pd.date_range("2020-01-01", periods=120, freq="h")
    bounds = (hours[2], hours[4], hours[45], hours[46])
    dev, bank, test = role_masks(hours, (), np.ones(len(hours), dtype=bool), bounds)
    assert dev.tolist() == [3] and bank[0] == 5 and bank[-1] == 44 and test[0] == 47
    values = np.arange(2 * BINS, dtype=float)
    prefix, window, clock, regime = raw_paths(np.column_stack((values, values)), (values % 4).astype(int))
    assert np.isnan(window[0, :9]).all() and regime[0, 9] == -1
    assert window[1, 0, 0] == values[306:366].mean() and regime[1, 0] == 305 % 4
    assert prefix[1, 0, 0] == values[360:366].mean() and clock[1, 0] == 0
    dates = pd.date_range("2020-01-01", periods=5, freq="D")
    sample = np.broadcast_to(np.tile(np.arange(60), (5, 1))[:, :, None], (5, 60, 2))
    groups = np.tile(np.arange(60) // 30, (5, 1))
    profile = profiles(sample, groups, dates, [0, 1, 2])
    assert list(profile["groups"]) == [0, 1]
    np.testing.assert_allclose(np.median(transform(sample, groups, profile), axis=1), 0)
    reference = np.repeat(np.arange(42, dtype=float)[:, None, None], 4, axis=1)
    reference = np.broadcast_to(reference, (42, 4, 2))
    _, alert, finite = fit_rank(reference, np.arange(40), np.arange(1, 5), reference[-2:])
    np.testing.assert_array_equal(alert[-1], [1, 1])
    np.testing.assert_array_equal((finite > 0).sum(axis=0), [1, 1])
    onset = hours[0] + pd.Timedelta(minutes=55)
    end = hours[1] + pd.Timedelta(minutes=5)
    (event,) = events_with_releases(
        hours[:2], np.array([[54, 60], [6, 0]]), [(onset, end)], [{10: {"target": [True, True]}}]
    )
    assert event["deadlines"][10]["delay"] == [None, 5.0]
    assert event["deadlines"][10]["early"] == [True, False]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    smoke()
    if args.smoke:
        print("Passed raw window boundaries, role separation, profile fallback, first release and mixed rank checks.")
        return
    years, arrays = {}, {}
    for year in (2020, 2022):
        years[str(year)], artifact = calculate(year)
        arrays.update({f"{year}_{name}": value for name, value in artifact.items()})
    summary = {
        "versions": {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__},
        "years": years,
        "primary": primary_result(years["2020"]),
    }
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    (out / "summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    np.savez_compressed(out / "paths.npz", **arrays)
    plot(summary, out / "comparison.png")


if __name__ == "__main__":
    main()

"""Evaluate an independently fitted compressor phase forecast on measured failures."""

import argparse
import json
import platform
import runpy
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

from fleetcal.period import PeriodCalibration

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parent
E71_ROOT = EXPERIMENTS / "E71-metropt-stale-forecast"
E71 = runpy.run_path(str(E71_ROOT / "replay.py"))
E51 = runpy.run_path(str(EXPERIMENTS / "E51-tp3-operating-cycle" / "diagnose.py"))
BINS, STEP = E71["BINS"], E71["TICK"]
HOUR = pd.Timedelta(hours=1)
START = pd.Timestamp("2022-01-01")
FIT = E71["BANK_START"]
SEEDS = (74800, 74801)
CLOCKS = {"minute": np.arange(1, 61), "five_minutes": np.arange(5, 61, 5), "end": np.array([60])}
NAMES = ("persistence", "phase")


def errors(values, mode, ticks):
    age, _ = E51["phases"](mode)
    base = np.abs(np.diff(values, axis=0, prepend=np.nan))
    residuals = np.full_like(base, np.nan)
    support = np.zeros_like(base, dtype=bool)
    cells = []
    keys = E51["PROFILES"]["phase"]
    for j, series in enumerate(values.T):
        table = E51["frame_for"](series, mode, age, ticks)
        fit = E51["fit_profile"](table[(table.time < FIT) & table.delta.notna()], keys)
        center = table.join(fit.center, on=keys).center
        support[1:, j] = center.notna() & table.delta.notna()
        residuals[1:, j] = np.abs(table.delta - center.fillna(0))
        cells.append(len(fit))
    np.testing.assert_array_equal(np.isfinite(base), np.isfinite(residuals))
    return np.stack((base, residuals), axis=1), support, cells


def whole_scores(loss):
    """Reset every hour and retain scores only through the first missing bin."""
    prefix = np.cumsum(loss, axis=1)
    checks = np.arange(6, BINS + 1, 6)
    return prefix[:, checks - 1] / checks[None, :, None, None]


def first_release(paths, cutoff, minutes):
    crossed = paths > cutoff[..., None, :]
    return np.where(crossed.any(axis=-2), minutes[crossed.argmax(axis=-2)], 0)


def threshold(values):
    return PeriodCalibration(values, horizon=BINS, level=0.025).threshold


def intervals(hours, alert):
    table = pd.DataFrame({"week": hours.to_period("W-SUN"), "count": (alert > 0).sum(axis=1)})
    blocks = table.groupby("week")["count"].agg(["sum", "size"]).to_numpy()
    bounds = []
    for seed in SEEDS:
        sample = np.random.default_rng(seed).integers(0, len(blocks), size=(4000, len(blocks)))
        sums = blocks[sample].sum(axis=1)
        bounds.append(np.quantile(sums[:, 0] / sums[:, 1], (0.025, 0.975)).tolist())
    return bounds


def finite_list(values):
    return [float(x) if np.isfinite(x) else None for x in values]


def events_table(events, loss, minutes, cutoff, alerted, baseline):
    output = []
    start_index = pd.DatetimeIndex(START + pd.to_timedelta(np.arange(len(alerted)) * 60, unit="min"))
    t = start_index.to_numpy()[:, None, None] + pd.to_timedelta(alerted.ravel(), unit="min").to_numpy().reshape(
        alerted.shape
    )
    for start, end in events:
        start_bin = (start - START) // STEP
        assert START + start_bin * STEP == start
        event_loss = loss[start_bin : start_bin + BINS]
        aligned = whole_scores(event_loss[None])[0, minutes - 1].transpose(1, 0, 2)
        reset = first_release(aligned, cutoff, minutes)
        starts_early = start.to_datetime64()
        record = {"start": start.isoformat(), "end": end.isoformat(), "deadlines": {}}
        for k, duration in enumerate((10, 30)):
            enough = end >= start + pd.Timedelta(minutes=duration)
            observed = event_loss[: duration * 6].mean(axis=0) if enough else np.full((2, 2), np.nan)
            latest = min(end, start + pd.Timedelta(minutes=duration))
            deadline = latest.to_datetime64()
            timely = (alerted > 0) & (t > starts_early) & (t <= deadline)
            delay = np.where(
                timely,
                (t - starts_early) / np.timedelta64(1, "m"),
                np.inf,
            ).min(axis=0)
            scope = (start_index.to_numpy() < deadline) & (
                start_index.to_numpy() + np.timedelta64(60, "m") > starts_early
            )
            early = ((alerted > 0) & (t <= starts_early) & scope[:, None, None]).any(axis=0)
            target = np.where(np.isfinite(observed), observed >= baseline[k], False)
            record["deadlines"][duration] = {
                "mae": [finite_list(q) for q in observed],
                "target": target.tolist(),
                "delay": [finite_list(q) for q in delay],
                "preempted_hours": early.tolist(),
                "known_start_release": [
                    [int(x) if 0 < x <= (latest - start) / pd.Timedelta(minutes=1) else None for x in row]
                    for row in reset
                ],
            }
        output.append(record)
    return output


def compare(summaries, path):
    fig, ax = plt.subplots(figsize=(8, 3.6), layout="constrained")
    x = np.arange(4)
    for i, method in enumerate(NAMES):
        heights = [row["test_false"][method][j] / row["hours"] for row in summaries.values() for j in range(2)]
        ax.bar(x + (i - 0.5) * 0.34, heights, width=0.34, label=("Постоянство", "Фазовый прогноз")[i])
    ax.axhline(0.025, color="0.45", linestyle="--")
    ax.set_xticks(x, ["TP3\n1 мин", "Масло\n1 мин", "TP3\n5 мин", "Масло\n5 мин"])
    ax.set_ylabel("Ложных адресов за час")
    ax.legend()
    fig.savefig(path, dpi=145)
    plt.close(fig)


def replay(smoke):
    calendar, events, values = E71["load"]()
    ticks = pd.date_range(START, periods=len(values), freq=STEP)
    with np.load(E71["SOURCE"] / "telemetry-10s.npz", allow_pickle=False) as raw:
        mode = raw["mode"][: len(values)]
    loss, supported, cells = errors(values, mode, ticks)
    if smoke:
        E51["smoke"]()
        changed = values.copy()
        split = (pd.Timestamp("2022-01-16") - START) // STEP
        changed[split:] += 1
        replayed, _, _ = errors(changed, mode, ticks)
        np.testing.assert_array_equal(loss[:split], replayed[:split])
        np.testing.assert_array_equal(
            first_release(np.array([[[1.0], [2.0]]]), np.array([1.0]), np.array([1, 2])), [[2]]
        )
        partial = np.ones((1, BINS, 2, 2))
        partial[:, 6, :, 0] = np.nan
        gapped = whole_scores(partial)
        assert np.isfinite(gapped[:, :1]).all()
        assert np.isnan(gapped[:, 1:, :, 0]).all()
        assert np.isfinite(gapped[:, :, :, 1]).all()
    hours = calendar[calendar >= E71["BANK_START"]]
    starts = ((hours - START) // STEP).to_numpy()
    rows = starts[:, None] + np.arange(-E71["STALE"], BINS)
    complete = np.isfinite(values[rows]).all(axis=(1, 2))
    allowed = np.ones(len(hours), dtype=bool)
    for a, b in events:
        allowed &= (hours + HOUR <= a - pd.Timedelta(days=1)) | (hours >= b + pd.Timedelta(days=1))
    bank = np.flatnonzero(complete & allowed & (hours < E71["BANK_END"]))
    test = np.flatnonzero(complete & allowed & (hours >= E71["TEST_START"]))
    with np.load(E71_ROOT / "results/paths.npz", allow_pickle=False) as frozen:
        np.testing.assert_array_equal(bank, frozen["bank_idx"])
        np.testing.assert_array_equal(test, frozen["test_idx"])
        np.testing.assert_array_equal(complete, frozen["complete"])
        saved = frozen["alarms"][test, 0]

    scores = whole_scores(loss.reshape(-1, BINS, 2, 2)).transpose(0, 2, 1, 3)
    offset = starts[0] // BINS
    baseline = np.median(scores[offset + bank][:, :, [9, 29], :], axis=0).transpose(1, 0, 2)
    targets = np.maximum(1.5 * baseline, baseline + E71["DELTA"])
    report, artifacts = {}, {"hours": hours.to_numpy(dtype="datetime64[s]"), "bank": bank, "test": test}
    for name, minutes in CLOCKS.items():
        selected = scores[:, :, minutes - 1]
        maxima = selected[offset + bank].max(axis=2)
        cut = np.array([[threshold(maxima[:, i, j]) for j in range(2)] for i in range(2)])
        decisions = first_release(selected, cut, minutes)
        pooled = np.empty((len(bank), 2, 2), dtype=int)
        for ix, row in enumerate(bank):
            other = np.delete(maxima, ix, axis=0)
            local = np.array([[threshold(other[:, i, j]) for j in range(2)] for i in range(2)])
            pooled[ix] = first_release(selected[offset + row], local, minutes)
        assert np.all((pooled > 0).sum(axis=0) <= len(bank) // 40)
        flags = decisions[offset + test]
        if name == "minute":
            np.testing.assert_array_equal(flags[:, 0], saved)
        report[name] = {
            "hours": len(test),
            "cutoffs": cut.tolist(),
            "finite_false": dict(zip(NAMES, (pooled > 0).sum(axis=0).tolist(), strict=True)),
            "test_false": dict(zip(NAMES, (flags > 0).sum(axis=0).tolist(), strict=True)),
            "intervals": {method: intervals(hours[test], flags[:, i]) for i, method in enumerate(NAMES)},
            "events": events_table(events, loss, minutes, cut, decisions, targets),
        }
        artifacts[f"{name}_release"] = decisions
        artifacts[f"{name}_pool_release"] = pooled
    per_period = {}
    for label, positions in (("bank", bank), ("test", test)):
        points = (starts[positions, None] + np.arange(BINS)).ravel()
        per_period[label] = {
            "mean_mae": loss[points].mean(axis=0).tolist(),
            "phase_forecast_fraction": supported[points].mean(axis=0).tolist(),
        }
    return {
        "versions": {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__},
        "bank_hours": len(bank),
        "bank_calendar": int((allowed & (hours < E71["BANK_END"])).sum()),
        "test_calendar": int((allowed & (hours >= E71["TEST_START"])).sum()),
        "fit_cells": cells,
        "forecast": per_period,
        "reference_mae": baseline.tolist(),
        "target_mae": targets.tolist(),
        "schedules": report,
    }, artifacts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    result, artifacts = replay(args.smoke)
    if args.smoke:
        print("Passed causal prefix, phase support, neutral gaps, and exact E71 coverage and release checks.")
        return
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    (out / "summary.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    np.savez_compressed(out / "paths.npz", **artifacts)
    compare({k: v for k, v in result["schedules"].items() if k != "end"}, out / "comparison.png")


if __name__ == "__main__":
    main()

"""Evaluate calibrated loss monitoring of stale forecasts on measured MetroPT paths."""

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from fleetcal.period import PeriodCalibration

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "E31-metropt-field" / "results"
BANK_START = pd.Timestamp("2022-01-15")
BANK_END = pd.Timestamp("2022-02-27")
TEST_START = pd.Timestamp("2022-03-01")
TICK = pd.Timedelta(seconds=10)
BINS = 360
STALE = 60
CHECKS = np.arange(6, BINS + 1, 6)
DELTA = np.array([0.05, 0.1])
CHANNELS = ("TP3", "Oil_temperature")


def load():
    audit = json.loads((SOURCE / "telemetry.json").read_text(encoding="utf-8"))
    if audit["md5"] != "83c713c0f8a6c2f24418cca999b2a8eb":
        raise ValueError("Expected the audited MetroPT v1 telemetry")
    events = [(pd.Timestamp(row["start"]), pd.Timestamp(row["end"])) for row in audit["events"]]
    calendar = pd.date_range("2022-01-01", audit["calendar_end_exclusive"], inclusive="left", freq="h")
    with np.load(SOURCE / "telemetry-10s.npz", allow_pickle=False) as data:
        values = data["means"]
    count = len(calendar) * BINS
    if len(values) < count or np.isfinite(values[count:]).any() or values.shape[1] != 3:
        raise ValueError("Telemetry does not match its audited calendar")
    return calendar, events, values[:count, :2].astype(float)


def window_paths(values, starts):
    bins = starts[:, None] + np.arange(-STALE, BINS)
    if (bins < 0).any() or (bins >= len(values)).any():
        raise ValueError("Window exceeds available calendar")
    raw = values[bins]
    observed = raw[:, STALE:]
    loss = np.abs(observed - raw[:, STALE - 1 : -1])
    stale_loss = np.abs(observed - raw[:, :BINS])
    cumulative = np.cumsum(np.stack([loss, stale_loss], axis=1), axis=2)
    return cumulative[:, :, CHECKS - 1] / CHECKS[None, None, :, None], np.isfinite(raw).all(axis=(1, 2))


def thresholds(paths, minimum):
    return np.array(
        [PeriodCalibration(bank, horizon=BINS, minimum_observations=minimum, level=0.025).threshold for bank in paths.T]
    )


def alerts(paths, cutoff, clock):
    passed = paths > cutoff[:, None, None, :]
    return np.where(passed.any(axis=2), clock[passed.argmax(axis=2)], 0)


def summarize(idxs, paths, alarm, end_alarm):
    normal, stale = paths[idxs, 0, 9], paths[idxs, 1, 9]
    eligible = stale >= np.maximum(normal * 1.5, normal + DELTA)
    rows = []
    for model, name in enumerate(CHANNELS):
        live = alarm[idxs, 1, model]
        end = end_alarm[idxs, 1, model]
        hits = eligible[:, model] & (live > 0) & (live <= 10)
        both = eligible[:, model] & (live > 0) & (end > 0)
        rows.append(
            {
                "model": name,
                "eligible": int(eligible[:, model].sum()),
                "timely": int(hits.sum()),
                "false": int((alarm[idxs, 0, model] > 0).sum()),
                "endpoint_false": int((end_alarm[idxs, 0, model] > 0).sum()),
                "end_hits": int((eligible[:, model] & (end > 0)).sum()),
                "median_timing": float(np.median(live[hits])) if hits.any() else None,
                "both": int(both.sum()),
                "median_saved": float(np.median(end[both] - live[both])) if both.any() else None,
            }
        )
    return {"paths": len(idxs), "models": rows}


def diagnostics(calendar, events, values, paths, cutoff):
    target_times = pd.DatetimeIndex([first for first, _ in events])
    starts = ((target_times - calendar[0]) // TICK).to_numpy()
    periods, complete = window_paths(values, starts)
    baseline = np.median(paths[:, 0, 9], axis=0)
    event_alarms = alerts(periods, np.tile(cutoff, (len(starts), 1)), CHECKS // 6)
    rows = []
    for i, first in enumerate(target_times):
        short_actual = periods[i, 0, 9]
        known = np.isfinite(short_actual)
        rows.append(
            {
                "start": first.isoformat(),
                "complete": bool(complete[i]),
                "short_loss": [float(n) if k else None for n, k in zip(short_actual, known, strict=True)],
                "eligible": np.where(
                    known, short_actual >= np.maximum(1.5 * baseline, baseline + DELTA), False
                ).tolist(),
                "timing": event_alarms[i, 0].tolist(),
            }
        )
    return {"median_reference_10min": baseline.tolist(), "events": rows}


def plot(summary, output):
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 3.55), layout="constrained")
    names = ("банк · роли", "поздние часы")
    for i, item in enumerate((summary["finite_roles"], summary["chronological"])):
        for j, row in enumerate(item["models"]):
            pos = i + (2 * j - 1) * 0.10
            label = row["model"] if i == 0 else None
            if row["eligible"]:
                axes[0].scatter(pos, row["timely"] / row["eligible"], color=f"C{j}", label=label)
        axes[1].scatter(i, sum(row["false"] for row in item["models"]) / item["paths"], color="C2")
    axes[0].axhline(0.60, color="0.4", linestyle="--")
    axes[0].legend()
    axes[0].set(ylabel="Доля выпусков за 10 мин", ylim=(0, 1.05))
    axes[1].axhline(0.05, color="0.4", linestyle="--")
    axes[1].set(ylabel="Ложные адреса за час")
    for axis in axes:
        axis.set_xticks([0, 1], names)
        axis.grid(axis="y", alpha=0.2)
    fig.savefig(output, dpi=160)
    plt.close(fig)


def replay(smoke):
    calendar, events, values = load()
    times = calendar[calendar >= BANK_START]
    starts = ((times - calendar[0]) // TICK).to_numpy()
    paths, complete = window_paths(values, starts)
    allowed = np.ones(len(times), dtype=bool)
    for first, last in events:
        allowed &= (times + pd.Timedelta(hours=1) <= first - pd.Timedelta(days=1)) | (
            times >= last + pd.Timedelta(days=1)
        )
    bank_calendar = (times < BANK_END) & allowed
    test_calendar = (times >= TEST_START) & allowed
    bank_idx = np.flatnonzero(bank_calendar & complete)
    test_idx = np.flatnonzero(test_calendar & complete)
    if len(bank_idx) < 40 or len(test_idx) < 20:
        raise ValueError("Too few measured comparison periods")
    bank_max = paths[bank_idx, 0].max(axis=1)
    bank_end = paths[bank_idx, 0, -1]
    base_cut = thresholds(bank_max, CHECKS[0])
    end_cut = thresholds(bank_end, BINS)
    cuts = np.tile(base_cut, (len(paths), 1))
    end_cuts = np.tile(end_cut, (len(paths), 1))
    for index, hour in enumerate(bank_idx):
        remaining = np.arange(len(bank_idx)) != index
        cuts[hour] = thresholds(bank_max[remaining], CHECKS[0])
        end_cuts[hour] = thresholds(bank_end[remaining], BINS)
    alarms = alerts(paths, cuts, CHECKS // 6)
    terminal = alerts(paths[:, :, -1:], end_cuts, CHECKS[-1:] // 6)
    if smoke:
        assert np.isposinf(PeriodCalibration([0.1], horizon=BINS, level=0.025).threshold)
        prefix, _ = window_paths(values, starts[:3])
        assert np.array_equal(prefix, paths[:3], equal_nan=True)
    months = {
        label: summarize(test_idx[np.isin(times[test_idx].month, month)], paths, alarms, terminal)
        for label, month in (("2022-03", [3]), ("2022-04", [4]), ("2022-05/06", [5, 6]))
    }
    result = {
        "finite_roles": summarize(bank_idx, paths, alarms, terminal),
        "chronological": summarize(test_idx, paths, alarms, terminal),
        "chronological_months": months,
        "calendar_reference": int(bank_calendar.sum()),
        "calendar_chronological": int(test_calendar.sum()),
        "full_calendar_reference": int((times < BANK_END).sum()),
        "full_calendar_chronological": int((times >= TEST_START).sum()),
        "thresholds": base_cut.tolist(),
        "end_thresholds": end_cut.tolist(),
        "actual_faults": diagnostics(calendar, events, values, paths[bank_idx], base_cut),
    }
    artifacts = {
        "hours": times.to_numpy(dtype="datetime64[s]"),
        "complete": complete,
        "bank_idx": bank_idx,
        "test_idx": test_idx,
        "paths": paths,
        "thresholds": cuts,
        "endpoint_thresholds": end_cuts,
        "alarms": alarms,
        "endpoint_alarms": terminal,
    }
    return result, artifacts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    result, artifacts = replay(args.smoke)
    if not args.smoke:
        output = HERE / "results"
        output.mkdir(exist_ok=True)
        (output / "summary.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        np.savez_compressed(output / "paths.npz", **artifacts)
        plot(result, output / "comparison.png")
    print(json.dumps(result))


if __name__ == "__main__":
    main()

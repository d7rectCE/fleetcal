"""Confirm a 16-hour window at a one-day budget and test measured residuals."""

import argparse
import json
import runpy
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
E65 = runpy.run_path(str(HERE.parent / "E65-daily-scale-fleet" / "replay.py"))
HOURS, PHI, SCALES = (E65[key] for key in ("HOURS", "PHI", "SCALES"))
fleet_paths, strict_threshold, first_crossing, rate, confidence_upper = (
    E65[key] for key in ("fleet_paths", "strict_threshold", "first_crossing", "rate", "confidence_upper")
)
source, plt = (E65["E63"][key] for key in ("source", "plt"))
DURATION = 16
STARTS = np.arange(HOURS - DURATION + 1)
RANK_LEVEL = 0.018
SEEDS = ((76701, 76702, 76703), (76711, 76712, 76713))


def fixed_window(paths, center, phi, df, scale):
    data = paths[:, -(HOURS + 1) :] - center
    current = data[:, 1:]
    previous = data[:, :-1]
    delta = current - phi * previous

    def density(x):
        return -(df + 1) / 2 * np.log1p((x / scale) ** 2 / df)

    null = density(delta)
    begin = density(current / 2 - phi * previous) - null - np.log(2)
    ongoing = density(delta / 2) - null - np.log(2)
    continuation = np.lib.stride_tricks.sliding_window_view(ongoing[:, 1:], DURATION - 1, axis=1)
    values = begin[:, : len(STARTS)] + continuation.sum(axis=2)
    return np.pad(values, ((0, 0), (DURATION - 1, 0)), constant_values=-np.inf)


def grow(paths, starts, center):
    adjusted = paths.copy()
    times = paths.shape[1] - HOURS + starts[:, None] + np.arange(DURATION)
    rows = np.arange(len(starts))[:, None]
    adjusted[rows, times] = 2 * adjusted[rows, times] - center
    return adjusted


def timing(first, starts):
    timely = (first >= starts) & (first < starts + DURATION)
    return timely, first[timely] - starts[timely] + 1


def summarize(null_first, changed_first, starts, thresholds):
    false = null_first >= 0
    local = [confidence_upper(false[:, k], 0.95) for k in range(2)]
    global_upper = sum(confidence_upper(false[:, k], 0.975) for k in range(2))
    mixed = [rate(int(false[: len(starts), k].sum()), len(starts), "less") for k in (1, 0)]
    detection = []
    for k in range(2):
        timely, delay = timing(changed_first[:, k], starts)
        detection.append(
            {
                "timely": rate(int(timely.sum()), len(starts), "greater"),
                "early": int(((changed_first[:, k] >= 0) & (changed_first[:, k] < starts)).sum()),
                "median_delay": float(np.median(delay)) if delay.size else None,
            }
        )
    return {
        "thresholds": thresholds,
        "null_days": len(false),
        "false_by_model": false.sum(axis=0).tolist(),
        "ev": float(false.sum() / len(false)),
        "ev_upper95": global_upper,
        "local_upper95": local,
        "mixed_healthy": mixed,
        "changed": detection,
        "passed": (
            global_upper <= 0.05
            and max(local) <= 0.025
            and max(r["ci95"][1] for r in mixed) <= 0.05
            and min(r["timely"]["ci95"][0] for r in detection) >= 0.60
        ),
    }


def synthetic(seeds, bank_n, test_n, alt_n):
    bank = fleet_paths(seeds[0], bank_n)
    test = fleet_paths(seeds[1], test_n)
    starts = np.random.default_rng(seeds[2]).integers(0, len(STARTS), size=alt_n)
    banks, cutoffs, null, changes = [], [], [], []
    for k, scale in enumerate(SCALES):
        args = (0, PHI, 4, scale)
        maxima = fixed_window(bank[:, k], *args).max(axis=1)
        th = float(strict_threshold(np.sort(maxima), RANK_LEVEL))
        banks.append(maxima)
        cutoffs.append(th)
        null.append(first_crossing(fixed_window(test[:, k], *args), th))
        changed = grow(test[:alt_n, k], starts, 0)
        changes.append(first_crossing(fixed_window(changed, *args), th))
    null, changes = np.column_stack(null), np.column_stack(changes)
    raw = {"starts": starts, "bank_maxima": np.column_stack(banks), "null_first": null, "changed_first": changes}
    return summarize(null, changes, starts, cutoffs) | {"seeds": seeds}, raw


def measured_inputs(turbine):
    frame, _ = source.field_data(turbine)
    data = frame.signed.to_numpy()
    days = frame.resample("D").size()
    if not days.eq(HOURS).all():
        raise ValueError("Expected complete nominal UTC grid")
    observed = data.reshape(-1, HOURS)
    lag = np.r_[np.nan, data[:-1]][::HOURS]
    paths = np.column_stack((lag, observed))
    complete = np.isfinite(paths).all(axis=1)
    quiet = ~frame.soft_event.resample("D").max().to_numpy()
    return days.index, paths, complete & quiet, source.fitted_null(frame)


def field():
    timestamps, signals, masks, parameters, banks, thresholds, first = [], [], [], [], [], [], []
    for turbine in (1, 2):
        index, paths, mask, args = measured_inputs(turbine)
        proxy2022 = (index.year == 2022) & mask
        maxima = fixed_window(paths[proxy2022], *args).max(axis=1)
        th = float(strict_threshold(np.sort(maxima), RANK_LEVEL))
        timestamps.append(index)
        signals.append(paths)
        masks.append(mask)
        parameters.append(args)
        banks.append(maxima)
        thresholds.append(th)
        first.append(first_crossing(fixed_window(paths, *args), th))
    if not timestamps[0].equals(timestamps[1]):
        raise ValueError("Measured paths do not share a UTC grid")
    index = timestamps[0]
    jointly_quiet = masks[0] & masks[1]
    rows = []
    raw = {"bank_WT01": banks[0], "bank_WT02": banks[1]}
    for year in (2023, 2024):
        common = (index.year == year) & jointly_quiet
        tests = int(common.sum())
        false = [int(np.count_nonzero(f[common] >= 0)) for f in first]
        exposures = np.tile(STARTS, tests)
        records = []
        for k, args in enumerate(parameters):
            observed = signals[k][common]
            changed = grow(np.repeat(observed, len(STARTS), axis=0), exposures, args[0])
            crossing = first_crossing(fixed_window(changed, *args), thresholds[k])
            timely, delay = timing(crossing, exposures)
            records.append(
                {
                    "timely": int(timely.sum()),
                    "total": len(exposures),
                    "estimate": float(timely.mean()),
                    "median_delay": float(np.median(delay)) if delay.size else None,
                }
            )
            raw[f"{year}_observed_WT0{k + 1}"] = first[k][common]
            raw[f"{year}_changed_WT0{k + 1}"] = crossing
        rows.append(
            {
                "year": year,
                "proxy_days": tests,
                "calendar_days": int((index.year == year).sum()),
                "false_by_model": false,
                "ev_proxy": sum(false) / tests,
                "changed": records,
                "passed_descriptive": sum(false) / tests <= 0.05 and min(r["estimate"] for r in records) >= 0.60,
            }
        )
        raw[f"{year}_dates"] = index[common].strftime("%Y-%m-%d").to_numpy(dtype="U10")
    report = {
        "bank_sizes": [len(bank) for bank in banks],
        "parameters": parameters,
        "thresholds": thresholds,
        "years": rows,
    }
    return report, raw


def checks():
    paths = fleet_paths(76700, 3)[:, 0]
    args = (0, PHI, 4, SCALES[0])
    result = fixed_window(paths, *args)
    assert np.isneginf(result[:, : DURATION - 1]).all()
    offset = paths.shape[1] - HOURS
    for start in (0, 5, 8):
        window = paths[:, offset + start - 1 : offset + start + DURATION]
        transformed = window.copy()
        transformed[:, 1:] /= 2
        null = E65["log_density"](window[:, 1:] - PHI * window[:, :-1], SCALES[0])
        alt = E65["log_density"](transformed[:, 1:] - PHI * transformed[:, :-1], SCALES[0])
        np.testing.assert_allclose(result[:, start + DURATION - 1], (alt - null - np.log(2)).sum(axis=1))
    missing = paths.copy()
    missing[:, -HOURS] = np.nan
    assert np.isnan(fixed_window(missing, *args)[:, DURATION - 1 : DURATION + 1]).all()
    assert np.isfinite(fixed_window(missing, *args)[:, DURATION + 1 :]).all()
    future = paths.copy()
    future[:, -5:] *= 2
    np.testing.assert_array_equal(fixed_window(future, *args)[:, :-5], result[:, :-5])


def plot(cohorts, measured, filename):
    fig, axes = plt.subplots(1, 2, figsize=(8.0, 3.4), layout="constrained")
    for idx, (subset, rows) in enumerate((("Известный закон", cohorts), ("Измеренные остатки", measured["years"]))):
        for k, row in enumerate(rows):
            x = k + 1 + 0.17 * (idx * 2 - 1)
            ev = row["ev_upper95"] if idx == 0 else row["ev_proxy"]
            detection = (
                min(r["timely"]["ci95"][0] for r in row["changed"])
                if idx == 0
                else min(r["estimate"] for r in row["changed"])
            )
            axes[0].scatter(x, ev, color=("#174868", "#aa6436")[idx], label=subset if k == 0 else None)
            axes[1].scatter(x, 100 * detection, color=("#174868", "#aa6436")[idx])
    axes[0].axhline(0.05, linestyle="--", color="#75848d")
    axes[1].axhline(60, linestyle="--", color="#75848d")
    axes[0].set(title="Суточный риск", ylabel="Ложные адреса за сутки")
    axes[1].set(title="Своевременность", ylabel="Доля, %")
    for ax in axes:
        ax.set(xticks=[1, 2], xticklabels=["1 / 2023", "2 / 2024"], ylim=(0, None), xlim=(0.55, 2.45))
    axes[0].legend(fontsize=8)
    fig.savefig(filename, dpi=160)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    checks()
    if args.smoke:
        for bank in (79, 139, 199):
            row, _ = synthetic(SEEDS[0], bank, 100, 35)
            json.dumps(row, allow_nan=False)
        print("Smoke passed.")
        return
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    rows, arrays = [], {}
    for index, seeds in enumerate(SEEDS, start=1):
        row, paths = synthetic(seeds, 9999, 24000, 6000)
        rows.append(row)
        arrays.update({f"cohort_{index}_{k}": v for k, v in paths.items()})
    report, field_arrays = field()
    arrays.update(field_arrays)
    result = {"synthetic": rows, "field": report}
    plot(rows, report, out / "comparison.png")
    np.savez_compressed(out / "paths.npz", **arrays)
    (out / "summary.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()

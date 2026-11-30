"""Test causal wind-scale standardization of a frozen 16-hour monitoring rule."""

import argparse
import json
import runpy
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
E67 = runpy.run_path(str(HERE.parent / "E67-two-shift-scale-fleet" / "replay.py"))
HOURS, STARTS, RANK_LEVEL = (E67[key] for key in ("HOURS", "STARTS", "RANK_LEVEL"))
source, fixed_window, first_crossing, strict_threshold, timing, grow, plt = (
    E67[key] for key in ("source", "fixed_window", "first_crossing", "strict_threshold", "timing", "grow", "plt")
)
BINS = np.array([4, 7, 10, 13])
PAIRS = ((1, 2), (4, 5))
METHODS = ("global", "wind")


def wind_scale(values, wind, selected):
    cells = np.digitize(wind, BINS)
    valid = selected & np.isfinite(values) & np.isfinite(wind)
    overall = max(1.0, float(np.median(np.abs(values[valid]))))
    scales = []
    for group in range(len(BINS) + 1):
        data = values[valid & (cells == group)]
        scale = max(1.0, float(np.median(np.abs(data)))) if len(data) >= 80 else overall
        scales.append(scale)
    predicted = np.asarray(scales)[cells]
    predicted[~np.isfinite(wind)] = np.nan
    return predicted, scales


def fit_without_center(series, selected):
    mask = selected & np.isfinite(series)
    pairs = mask[:-1] & mask[1:]
    lag, current = series[:-1][pairs], series[1:][pairs]
    phi = float(lag @ current / (lag @ lag))
    if abs(phi) >= 1:
        raise ValueError("Expected a stationary AR parameter")
    df, _, scale = stats.t.fit(current - phi * lag, floc=0)
    return (0.0, phi, float(df), float(scale))


def to_paths(source_values):
    previous = np.r_[np.nan, source_values[:-1]][::HOURS]
    return np.column_stack((previous, source_values.reshape(-1, HOURS)))


def prepare(turbine):
    frame, _ = source.field_data(turbine)
    signed = frame.signed.to_numpy()
    wind = frame.lag_wind.to_numpy()
    context = (frame.index.year == 2020) & frame.healthy_soft.to_numpy()
    params = source.fitted_null(frame)
    center = params[0]
    scales, levels = wind_scale(signed - center, wind, context)
    standardized = (signed - center) / scales
    by_method = {"global": to_paths(signed), "wind": to_paths(standardized)}
    parameters = {"global": params, "wind": fit_without_center(standardized, context)}
    daily = frame.resample("D").size()
    if not daily.eq(HOURS).all():
        raise ValueError("Incomplete nominal UTC grid")
    mask = np.isfinite(by_method["global"]).all(axis=1) & np.isfinite(by_method["wind"]).all(axis=1)
    mask &= ~frame.soft_event.resample("D").max().to_numpy()
    baseline = mask & (daily.index.year == 2022)
    banks, thresholds, first = {}, {}, {}
    for name in METHODS:
        paths = by_method[name]
        bank = fixed_window(paths[baseline], *parameters[name]).max(axis=1)
        cut = float(strict_threshold(np.sort(bank), RANK_LEVEL))
        banks[name] = bank
        thresholds[name] = cut
        first[name] = first_crossing(fixed_window(paths, *parameters[name]), cut)
    return daily.index, mask, by_method, parameters, thresholds, first, banks, levels


def evaluation(turbines):
    units = [prepare(t) for t in turbines]
    index = units[0][0]
    if not index.equals(units[1][0]):
        raise ValueError("UTC indices differ")
    common = units[0][1] & units[1][1]
    rows, raw = [], {}
    for year in (2023, 2024):
        eligible = common & (index.year == year)
        start_hours = np.tile(STARTS, int(eligible.sum()))
        raw[f"{year}_dates"] = index[eligible].strftime("%Y-%m-%d").to_numpy(dtype="U10")
        row = {"year": year, "proxy_days": int(eligible.sum()), "calendar_days": int((index.year == year).sum())}
        for name in METHODS:
            false, events = [], []
            for pos, (_, _, paths, args, thresholds, first, _, _) in enumerate(units):
                chronological = first[name][eligible]
                false.append(int((chronological >= 0).sum()))
                inputs = np.repeat(paths[name][eligible], len(STARTS), axis=0)
                changed = grow(inputs, start_hours, args[name][0])
                detected = first_crossing(fixed_window(changed, *args[name]), thresholds[name])
                timely, delays = timing(detected, start_hours)
                events.append(
                    {
                        "count": int(timely.sum()),
                        "total": len(timely),
                        "rate": float(timely.mean()),
                        "median_delay": float(np.median(delays)) if delays.size else None,
                    }
                )
                raw[f"{year}_{name}_WT0{turbines[pos]}_null"] = chronological
                raw[f"{year}_{name}_WT0{turbines[pos]}_alt"] = detected
            ev = sum(false) / row["proxy_days"]
            row[name] = {
                "false_addresses": false,
                "ev_proxy": ev,
                "changed": events,
                "passed_descriptive": ev <= 0.05 and min(r["rate"] for r in events) >= 0.60,
            }
        rows.append(row)
    for t, unit in zip(turbines, units):
        raw.update({f"WT0{t}_{name}_bank": unit[6][name] for name in METHODS})
    return {
        "turbines": turbines,
        "bank_sizes": [len(unit[6]["global"]) for unit in units],
        "parameters": [unit[3] for unit in units],
        "thresholds": [unit[4] for unit in units],
        "wind_scales": [unit[7] for unit in units],
        "years": rows,
    }, raw


def checks():
    values, bins = wind_scale(np.arange(100.0), np.r_[np.full(99, 2.0), np.nan], np.ones(100, dtype=bool))
    assert len(bins) == 5 and bins[0] == 49.0
    assert np.isnan(values[-1])
    assert to_paths(np.arange(48))[1, 0] == 23
    np.testing.assert_array_equal(to_paths(np.arange(48))[1, 1:], np.arange(24, 48))


def plot(holdout, path):
    fig, axes = plt.subplots(1, 2, figsize=(8, 3.4), layout="constrained")
    for idx, (name, label, color) in enumerate(
        (("global", "Глобальный масштаб", "#174868"), ("wind", "Масштаб по ветру", "#aa6436"))
    ):
        x = np.arange(2) + 0.17 * (2 * idx - 1)
        rows = [d[name] for d in holdout["years"]]
        axes[0].scatter(x, [r["ev_proxy"] for r in rows], label=label, color=color)
        axes[1].scatter(x, [100 * min(s["rate"] for s in r["changed"]) for r in rows], color=color)
    axes[0].axhline(0.05, linestyle="--", color="#75848d")
    axes[1].axhline(60, linestyle="--", color="#75848d")
    axes[0].set(title="Ложные адреса", ylabel="Адреса за прокси-сутки")
    axes[1].set(title="Срок реакции", ylabel="Худшая доля в срок, %")
    for ax in axes:
        ax.set(xticks=[0, 1], xticklabels=["2023", "2024"], ylim=(0, None), xlim=(-0.5, 1.5))
    axes[0].legend(fontsize=8)
    fig.savefig(path, dpi=160)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    checks()
    if args.smoke:
        E67["checks"]()
        print("Smoke passed.")
        return
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    summaries, arrays = [], {}
    for idx, pair in enumerate(PAIRS, start=1):
        summary, raw = evaluation(pair)
        summaries.append(summary)
        arrays.update({f"pair_{idx}_{k}": v for k, v in raw.items()})
    np.savez_compressed(out / "paths.npz", **arrays)
    plot(summaries[1], out / "comparison.png")
    (out / "summary.json").write_text(json.dumps(summaries, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(summaries, allow_nan=False))


if __name__ == "__main__":
    main()

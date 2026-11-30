"""Replay the stock Page–Hinkley on the working MetroPT pressure sensor."""

import argparse
import json
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd
import river
from numba import njit
from river.drift import PageHinkley

HERE = Path(__file__).resolve().parent
TELEMETRY = HERE.parent / "E31-metropt-field" / "results"
START = pd.Timestamp("2022-01-01")
FIT_END = pd.Timestamp("2022-01-15")
BANK_END = pd.Timestamp("2022-02-27")
TEST_START = pd.Timestamp("2022-02-28")
STEP = 10
BINS_PER_HOUR = 360
SEEDS = (74800, 74801)


def load(smoke):
    audit = json.loads((TELEMETRY / "telemetry.json").read_text(encoding="utf8"))
    if audit["md5"] != "83c713c0f8a6c2f24418cca999b2a8eb":
        raise ValueError("expected the complete verified MetroPT v1")
    events = [(pd.Timestamp(row["start"]), pd.Timestamp(row["end"])) for row in audit["events"]]
    with np.load(TELEMETRY / "telemetry-10s.npz", allow_pickle=False) as source:
        pressure, mode = source["means"][:, 0].copy(), source["mode"]
    bins = (pd.Timestamp(audit["calendar_end_exclusive"]) - START) // pd.Timedelta(seconds=STEP)
    if len(pressure) < bins or len(mode) != len(pressure) or np.isfinite(pressure[bins:]).any():
        raise ValueError("telemetry grid is inconsistent with its audited calendar")
    if smoke:
        bins = 3 * 24 * BINS_PER_HOUR
    return pressure[:bins], mode[:bins], events


@njit(cache=True)
def continuous_score(values, minimum, delta, threshold, decay):
    """Continuous form of the installed two-sided River statistic."""
    scores = np.full(len(values), np.nan)
    flags = np.zeros(len(values), dtype=np.bool_)
    reset = True
    count = 0
    mean = positive = negative = 0.0
    smallest, largest = np.inf, -1.0
    for i, value in enumerate(values):
        if not np.isfinite(value):
            continue
        if reset:
            reset = False
            count = 0
            mean = positive = negative = 0.0
            smallest, largest = np.inf, -1.0
        count += 1
        mean += (1.0 / count) * (value - mean)
        deviation = value - mean
        positive = decay * positive + deviation - delta
        negative = decay * negative + deviation + delta
        smallest = min(smallest, positive)
        largest = max(largest, negative)
        if count >= minimum:
            scores[i] = max(positive - smallest, largest - negative)
            flags[i] = scores[i] > threshold
            reset = flags[i]
    return scores, flags


def stock_replay(pressure):
    stock = PageHinkley()
    if stock.mode != "both":
        raise ValueError("this score requires the two-sided native detector")
    flags = np.zeros(len(pressure), dtype=bool)
    started = perf_counter()
    for i in np.flatnonzero(np.isfinite(pressure)):
        stock.update(pressure[i])
        flags[i] = stock.drift_detected
    elapsed = perf_counter() - started
    score, derived = continuous_score(pressure, stock.min_instances, stock.delta, stock.threshold, stock.alpha)
    np.testing.assert_array_equal(derived, flags)
    settings = {key: getattr(stock, key) for key in ("min_instances", "delta", "threshold", "alpha", "mode")}
    return score, flags, settings, elapsed


def smoke_checks():
    quiet = np.ones(120)
    for values in (quiet, np.r_[quiet, np.full(190, 11)], np.r_[quiet, np.nan, quiet - 10, quiet]):
        stock_replay(values)


def hours_table(pressure, flags, usable, events):
    hours = pd.date_range(START, periods=len(pressure) // BINS_PER_HOUR, freq="h")
    starts = pd.Series(hours)
    role = np.select(
        [starts < FIT_END, starts < BANK_END, starts < TEST_START], ["development", "bank", "gap"], default="test"
    )
    proxy = np.ones(len(hours), bool)
    for first, last in events:
        proxy &= (hours + pd.Timedelta(hours=1) <= first - pd.Timedelta(days=1)) | (
            hours >= last + pd.Timedelta(days=1)
        )
    observed = np.isfinite(pressure).reshape(-1, BINS_PER_HOUR).sum(axis=1)
    scored = usable.reshape(-1, BINS_PER_HOUR).sum(axis=1)
    return pd.DataFrame(
        {
            "start": hours,
            "role": role,
            "observed_bins": observed,
            "scored_bins": scored,
            "covered": observed >= 0.75 * BINS_PER_HOUR,
            "proxy_normal": proxy,
            "flags": flags.reshape(-1, BINS_PER_HOUR).sum(axis=1),
        }
    )


def load_summary(hours):
    rows = []
    for role, block in hours.groupby("role", sort=False):
        normals = block[block.proxy_normal & block.covered].assign(hit=lambda table: table["flags"].gt(0))
        if len(normals):
            weeks = normals.groupby(normals.start.dt.to_period("W-SUN")).hit.agg(["sum", "count"]).to_numpy()
        for seed in SEEDS:
            low, high = (None, None)
            if len(normals):
                idx = np.random.default_rng(seed).integers(0, len(weeks), size=(4000, len(weeks)))
                totals = weeks[idx].sum(axis=1)
                low, high = np.quantile(totals[:, 0] / totals[:, 1], [0.025, 0.975])
            rows.append(
                {
                    "role": role,
                    "hours": len(block),
                    "covered_hours": int(block.covered.sum()),
                    "observed_bins": int(block.observed_bins.sum()),
                    "flag_total": int(block["flags"].sum()),
                    "flags_in_undercovered_hours": int(block.loc[~block.covered, "flags"].sum()),
                    "proxy_hours": len(normals),
                    "flagged_proxy_hours": int(normals.hit.sum()),
                    "proxy_flags": int(normals["flags"].sum()),
                    "flags_per_observed_proxy_day": float(normals["flags"].sum() * 24 / len(normals))
                    if len(normals)
                    else None,
                    "seed": seed,
                    "week_low": low,
                    "week_high": high,
                }
            )
    return pd.DataFrame(rows)


def event_summary(pressure, flags, ticks, events):
    rows = []
    for first, last in events:
        before = (ticks > first - pd.Timedelta(hours=6)) & (ticks <= first)
        full = (ticks > first) & (ticks <= last)
        early = full & (ticks <= first + pd.Timedelta(hours=1))
        hits = ticks[early & flags]
        rows.append(
            {
                "onset": first,
                "end": last,
                "before_observed": int(np.isfinite(pressure[before]).sum()),
                "early_observed": int(np.isfinite(pressure[early]).sum()),
                "early_calendar_bins": int(early.sum()),
                "full_observed": int(np.isfinite(pressure[full]).sum()),
                "before_flags": int((before & flags).sum()),
                "early_flags": len(hits),
                "full_flags": int((full & flags).sum()),
                "first_after": hits[0] if len(hits) else pd.NaT,
                "delay_seconds": (hits[0] - first).total_seconds() if len(hits) else None,
                "before_pressure_median": float(np.nanmedian(pressure[before]))
                if np.isfinite(pressure[before]).any()
                else None,
                "early_pressure_median": float(np.nanmedian(pressure[early]))
                if np.isfinite(pressure[early]).any()
                else None,
            }
        )
    return pd.DataFrame(rows)


def diagnostics(pressure, mode, ticks):
    selected = ticks <= BANK_END
    x = pressure[selected]
    valid = np.isfinite(x)
    lags = {}
    counts = np.r_[0, np.cumsum(~valid)]
    for lag in (1, 6):
        complete = counts[lag + 1 :] == counts[: -(lag + 1)]
        lags[str(lag * STEP)] = float(np.corrcoef(x[:-lag][complete], x[lag:][complete])[0, 1])
    previous = np.r_[-1, mode[:-1]][selected]
    physical_hours = (ticks[selected] - pd.Timedelta(seconds=STEP)).hour
    frame = pd.DataFrame({"pressure": x, "previous_mode": previous, "hour": physical_hours})
    frame = frame.dropna(subset=["pressure"])
    modes = frame.groupby("previous_mode").pressure.agg(
        ["size", "median", lambda y: y.quantile(0.75) - y.quantile(0.25)]
    )
    repeated = valid[1:] & valid[:-1] & (x[1:] == x[:-1])
    flat_runs = np.diff(np.r_[-1, np.flatnonzero(~repeated), len(repeated)])
    edges = np.diff(np.r_[False, ~valid, False].astype(np.int8))
    gaps = np.flatnonzero(edges < 0) - np.flatnonzero(edges > 0)
    return {
        "acfs_at_seconds": lags,
        "unique_values": int(np.unique(x[valid]).size),
        "equal_adjacent_pairs": int(repeated.sum()),
        "longest_flat_run_bins": int(flat_runs.max()),
        "missing_runs": len(gaps),
        "longest_gap_bins": int(gaps.max()) if len(gaps) else 0,
        "mode_count_median_iqr": modes.to_numpy().tolist(),
        "mode_codes": modes.index.tolist(),
        "hour_medians": frame.groupby("hour").pressure.median().to_dict(),
    }


def plot(ticks, pressure, flags, events, output):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.dates as mdates
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False})
    fig, axes = plt.subplots(3, 1, figsize=(11, 7.8), layout="constrained")
    fig.suptitle("MetroPT · Давление TP3 и штатные сигналы Page–Hinkley", fontsize=15, fontweight="bold")
    for index, (ax, (first, last)) in enumerate(zip(axes, events, strict=True)):
        until = min(first + pd.Timedelta(hours=1), last)
        nearby = (ticks > first - pd.Timedelta(hours=2)) & (ticks <= first + pd.Timedelta(hours=2))
        ax.plot(ticks[nearby], pressure[nearby], color="#224e72", lw=1.15, label="Измеренное давление")
        marked = nearby & flags
        ax.scatter(ticks[marked], pressure[marked], color="#bc4034", s=12, zorder=4, label="Штатный флаг")
        ax.axvspan(first, until, color="#f4c890", alpha=0.38, label="Проверка раннего обнаружения")
        ax.axvline(first, color="#6d3740", ls="--", lw=0.8)
        kind = "утечка масла" if first == pd.Timestamp("2022-05-30 12:00") else "утечка воздуха"
        ax.set_title(f"{first:%d.%m.%Y} · {kind}, {first:%H:%M} по журналу", loc="left")
        ax.set_ylabel("Давление, бар")
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
        ax.grid(axis="y", alpha=0.2)
        if index == 0:
            ax.legend(frameon=False, loc="lower left", ncols=3, fontsize=8)
    fig.savefig(output / "pressure-events.png", dpi=155, facecolor="white")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    smoke_checks()
    pressure, mode, events = load(args.smoke)
    score, flags, settings, elapsed = stock_replay(pressure)
    ticks = pd.date_range(START + pd.Timedelta(seconds=STEP), periods=len(pressure), freq=f"{STEP}s")
    hours = hours_table(pressure, flags, np.isfinite(score), events)
    output = HERE / "results" / ("smoke" if args.smoke else "full")
    output.mkdir(parents=True, exist_ok=True)
    hours.to_csv(output / "hours.csv", index=False)
    load_summary(hours).to_csv(output / "summary.csv", index=False)
    pd.DataFrame({"time": ticks[flags], "pressure": pressure[flags], "score": score[flags]}).to_csv(
        output / "flags.csv", index=False
    )
    result = {
        "river": river.__version__,
        "settings": settings,
        "updates": int(np.isfinite(pressure).sum()),
        "stock_seconds": elapsed,
        "diagnostics": diagnostics(pressure, mode, ticks),
    }
    if not args.smoke:
        event_summary(pressure, flags, ticks, events).to_csv(output / "events.csv", index=False)
        np.savez_compressed(output / "native-score.npz", score=score, flag=flags)
        plot(ticks, pressure, flags, events, output)
    (output / "metadata.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    main()

"""Reproduce E57 from the local E03 and E26 archives."""

import argparse
import json
import platform
from time import perf_counter

import numpy as np
import pandas as pd
import river
from paths import ROOT, SEEDS, field_data, fitted_null, native_flags, simulate
from scipy.stats import binomtest

from fleetcal import CandidateCalibration


def interval(k, n):
    if not n:
        return (np.nan, np.nan)
    ci = binomtest(int(k), int(n)).proportion_ci()
    return float(ci.low), float(ci.high)


def known_null(smoke):
    rows = []
    for seed in SEEDS:
        rng = np.random.default_rng(seed)
        params = (0, 0.45, 4, 6)
        bank = simulate(rng, 39 if smoke else 4095, params)
        cal = CandidateCalibration(bank, basis="exchangeable_periods")
        for scenario, n, scale in [("null", 8000, 1.0), ("scale_x2", 1000, 2.0)]:
            days = simulate(rng, 40 if smoke else n, params, scale)
            selected = period = first = 0
            for day in days:
                records = [cal.score_candidate(j, s) for j, s in enumerate(day, 1)]
                period += any(r.period_pvalue <= 0.05 for r in records)
                if records:
                    selected += 1
                    first += records[0].candidate_pvalue <= 0.05
            for unit, hit, count in [("all_days", period, len(days)), ("days_with_first_flag", first, selected)]:
                lo, hi = interval(hit, count)
                rows.append(
                    {"seed": seed, "scenario": scenario, "unit": unit, "hits": hit, "n": count, "lo": lo, "hi": hi}
                )
    return pd.DataFrame(rows)


def paths_by_day(series, dates):
    groups = {
        date: [float(v) if pd.notna(v) else None for v in values]
        for date, values in series.groupby(series.index.normalize())
    }
    return [groups.get(day, []) for day in dates]


def episodes(frame):
    blocks = frame.loss.resample("6h").agg(["mean", "count"])
    normal = frame.soft_event.resample("6h").max().eq(False)
    complete = blocks["count"].eq(6)
    early = blocks.loc[complete & normal & (blocks.index.year == 2021), "mean"]
    cutoff = early.quantile(0.9)
    rows = []
    for year in (2023, 2024):
        part = blocks.loc[str(year)]
        high = (part["count"] == 6) & (part["mean"] > cutoff)
        for start in np.flatnonzero(
            (high & ~high.shift(fill_value=False) & high.shift(-1, fill_value=False)).to_numpy()
        ):
            rows.append((part.index[start], part["mean"].iloc[start + 1]))
    return rows, float(cutoff)


def assess(name, stream, cal, unit="period", stock=False):
    rows = []
    for date, flags in stream.groupby(stream.index.normalize()):
        monitor = cal.start_period()
        first_release = True
        for time, score in flags.items():
            r = monitor.on_flag(None if pd.isna(score) else score)
            tail = r.candidate_tail if unit == "candidate" else r.period_tail
            release = first_release and (stock or (tail is not None and tail <= 0.05))
            if release:
                first_release = False
            rows.append(
                (
                    name,
                    date,
                    time,
                    r.ordinal,
                    score,
                    r.matching_periods,
                    r.reference_periods,
                    r.candidate_tail,
                    r.period_tail,
                    r.basis,
                    r.status,
                    release,
                )
            )
    return pd.DataFrame(
        rows,
        columns=[
            "method",
            "day",
            "time",
            "ordinal",
            "score",
            "matching",
            "reference",
            "candidate_tail",
            "period_tail",
            "basis",
            "status",
            "published",
        ],
    )


def summarize(records, days, events):
    field = []
    episode_rows = []
    daily = days.copy()
    for method, flags in records.groupby("method"):
        issued = flags.loc[flags.published, "time"]
        daily[method] = daily.index.isin(issued.dt.normalize())
        for start, next_mae in events:
            end = start + pd.Timedelta(hours=6)
            hits = issued.loc[(issued >= start) & (issued < end)]
            native = flags.loc[(flags.time >= start) & (flags.time < end)]
            episode_rows.append(
                {
                    "method": method,
                    "start": start,
                    "following_mae": next_mae,
                    "candidates": len(native),
                    "detected": bool(len(hits)),
                    "delay_h": (hits.min() - start).total_seconds() / 3600 if len(hits) else np.nan,
                }
            )
        for year, d in daily.groupby(daily.index.year):
            f = flags.loc[flags.time.dt.year == year]
            on_proxy = d.loc[d.proxy, method]
            ev = [r for r in episode_rows if r["method"] == method and r["start"].year == year]
            found = [r for r in ev if r["detected"]]
            field.append(
                {
                    "method": method,
                    "year": year,
                    "calendar": len(d),
                    "proxy": len(on_proxy),
                    "flags": len(f),
                    "scored": int(f.period_tail.notna().sum()),
                    "published_days": int(d[method].sum()),
                    "proxy_hits": int(on_proxy.sum()),
                    "episodes": len(ev),
                    "detected": len(found),
                    "possible": sum(r["candidates"] > 0 for r in ev),
                    "following_mae": float(np.mean([r["following_mae"] for r in found])) if found else np.nan,
                    "median_delay_h": float(np.median([r["delay_h"] for r in found])) if found else np.nan,
                }
            )
    return pd.DataFrame(field), pd.DataFrame(episode_rows), daily


def paired(daily, methods):
    """Resample contiguous calendar blocks jointly, keeping years separate."""
    rows = []
    for year, data in daily.groupby(daily.index.year):
        block = np.arange(len(data)) // 14
        admitted = data.proxy.astype(int)
        sizes = admitted.groupby(block).sum().to_numpy()
        for method in methods:
            diff = (data[method].astype(int) - data.native_days.astype(int)) * admitted
            counts = diff.groupby(block).sum().to_numpy()
            observed = counts.sum() / sizes.sum()
            for seed in SEEDS:
                rng = np.random.default_rng(seed)
                picks = rng.integers(0, len(sizes), size=(2000, len(sizes)))
                denom = sizes[picks].sum(axis=1)
                samples = counts[picks].sum(axis=1)[denom > 0] / denom[denom > 0]
                lo, hi = np.quantile(samples, [0.05, 0.95])
                absolute = (data[method].astype(int) * admitted).groupby(block).sum().to_numpy()
                rates = absolute[picks].sum(axis=1)[denom > 0] / denom[denom > 0]
                rate_lo, rate_hi = np.quantile(rates, [0.025, 0.975])
                rows.append(
                    {
                        "year": year,
                        "method": method,
                        "seed": seed,
                        "diff": observed,
                        "lo": lo,
                        "hi": hi,
                        "equivalent": lo >= -0.01 and hi <= 0.01,
                        "proxy_lo": rate_lo,
                        "proxy_hi": rate_hi,
                    }
                )
    return pd.DataFrame(rows)


def save_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False), encoding="utf8")


def run(smoke=False):
    start = perf_counter()
    out = ROOT / ("smoke" if smoke else "results")
    out.mkdir(exist_ok=True)
    known_null(smoke).to_csv(out / "known.csv", index=False)
    if smoke:
        checks = CandidateCalibration([[], [1], [None, 2]]).start_period()
        assert checks.on_flag(1).period_tail == 0.75
        assert checks.on_flag(2).candidate_tail == 1
        print("Three smoke cases passed")
        return
    loaded_at = perf_counter()
    frame, audits = field_data()
    replay_at = perf_counter()
    raw = native_flags(frame.loss)
    preprocessed = native_flags(frame.transformed)
    day_groups = frame.resample("D")
    days = pd.DataFrame({"hours": day_groups.loss.count(), "soft_event": day_groups.soft_event.max()})
    days["proxy"] = (days.hours >= 20) & ~days.soft_event
    bank_dates = days.loc["2022"].loc[lambda x: x.proxy].index
    dev_dates = days.loc["2021"].loc[lambda x: x.proxy].index
    options = {}
    streams = {50: raw}
    for threshold in [50, 100, 200, 400, 800]:
        if threshold not in streams:
            streams[threshold] = native_flags(frame.loss, threshold)
        options[threshold] = dev_dates.isin(streams[threshold].index.normalize()).mean()
    chosen = min(options, key=lambda k: (abs(options[k] - 0.05), -k))
    cal_at = perf_counter()
    original_bank = paths_by_day(raw, bank_dates)
    save_json(
        out / "reference.json",
        {
            "period": "UTC day at nominal fact time",
            "detector": "River PageHinkley 0.26.1",
            "score": "two-sided native contrast on loss in pp",
            "periods": original_bank,
        },
    )
    original = CandidateCalibration(original_bank)
    models = fitted_null(frame)
    records = []
    for seed in SEEDS:
        model_bank = simulate(np.random.default_rng(seed), 4095, models)
        records.append(assess(f"ar_t_{seed}", raw.loc["2023":], CandidateCalibration(model_bank, basis="fitted_model")))
    records.extend(
        [
            assess("native_days", raw.loc["2023":], original),
            assess("native_selected", raw.loc["2023":], original, unit="candidate"),
            assess("stock", raw.loc["2023":], original, stock=True),
        ]
    )
    tuned = streams[chosen]
    records.append(
        assess("tuned_stock", tuned.loc["2023":], CandidateCalibration(paths_by_day(tuned, bank_dates)), stock=True)
    )
    for name, stream in [
        ("preprocessed", preprocessed),
        ("quality_wind", frame.excess6.reindex(raw.index)),
        ("mean6", frame.raw6.reindex(raw.index)),
        ("corridor", frame.corridor.reindex(raw.index)),
    ]:
        records.append(assess(name, stream.loc["2023":], CandidateCalibration(paths_by_day(stream, bank_dates))))
    candidate_rows = pd.concat(records, ignore_index=True)
    events, event_cutoff = episodes(frame)
    field, event_rows, daily = summarize(candidate_rows, days.loc["2023":], events)
    absolute = raw.loc["2023":].index
    overlaps = {}
    for name, flags in candidate_rows.groupby("method"):
        idx = pd.DatetimeIndex(flags.time)
        overlaps[name] = {"added": len(idx.difference(absolute)), "removed": len(absolute.difference(idx))}
    for filename, data in [
        ("field", field),
        ("candidates", candidate_rows),
        ("episodes", event_rows),
        ("daily", daily.rename_axis("day").reset_index()),
        ("paired", paired(daily, field.method.unique())),
    ]:
        data.to_csv(out / f"{filename}.csv", index=False)
    save_json(
        out / "audit.json",
        {
            "source": audits,
            "bank_days": len(bank_dates),
            "candidate_days": sum(map(bool, original_bank)),
            "tuning": {str(k): v for k, v in options.items()},
            "chosen_threshold": chosen,
            "field_fit": models,
            "cutoff_mae": event_cutoff,
            "candidate_changes": overlaps,
            "python": platform.python_version(),
            "river": river.__version__,
            "seeds": SEEDS,
            "timing_s": {
                "known": loaded_at - start,
                "ingest": replay_at - loaded_at,
                "native_and_tuning": cal_at - replay_at,
                "assessment_and_output": perf_counter() - cal_at,
            },
        },
    )
    print(field.to_string(index=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    run(parser.parse_args().smoke)

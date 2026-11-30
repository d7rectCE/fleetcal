"""Replay the two frozen WT02 transfers and exercise fleetcal's onboarding API."""

import argparse
import json
import sys
from dataclasses import asdict
from datetime import date, timedelta
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd
import river
from river.drift import KSWIN
from scipy.stats import ks_2samp

from fleetcal import CandidateCalibration, ValidationDay, validate_transfer

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "E57-candidate-calibration"))
from paths import field_data, native_flags

PH_GRID = (50, 100, 200, 400, 800)
KS_GRID = (0.005, 0.002, 0.001, 0.0005, 0.0001)
SEEDS = (75800, 75801)


def grouped(series):
    return {
        d.date(): {int(t.hour): float(v) for t, v in rows.items()}
        for d, rows in series.groupby(series.index.normalize())
    }


def reference(series, dates):
    by_day = grouped(series)
    return {d.date(): list(by_day.get(d.date(), {}).values()) for d in dates}


def ks_flags(series, alpha, seed):
    detector = KSWIN(alpha=alpha, window_size=100, stat_size=30, seed=seed)
    times, scores = [], []
    for t, v in series.dropna().items():
        detector.update(v)
        if detector.drift_detected:
            times.append(t)
            scores.append(float(-np.log10(detector.p_value)))
    return pd.Series(scores, index=pd.DatetimeIndex(times, tz="UTC"), dtype="float64")


def early_events(frame):
    blocks = frame.loss.resample("6h").agg(["mean", "count"])
    normal = ~frame.soft_event.resample("6h").max()
    cutoff = float(blocks.loc[normal & blocks["count"].eq(6) & (blocks.index.year == 2021), "mean"].quantile(0.9))
    by_day = {}
    for year in (2023, 2024):
        y = blocks.loc[str(year)]
        high = y["count"].eq(6) & y["mean"].gt(cutoff)
        starts = y.index[high & ~high.shift(fill_value=False) & high.shift(-1, fill_value=False)]
        for start in starts:
            by_day.setdefault(start.date(), []).append((start.hour, start.hour + 6))
    return cutoff, by_day


def get_stream(series, kind, setting, seed):
    if kind == "PH":
        return native_flags(series, setting)
    return ks_flags(series, setting, seed)


def analyze(frame, kind, seed, proxy, event_map, floor_loss, out):
    began = perf_counter()
    grid = PH_GRID if kind == "PH" else KS_GRID
    primary = get_stream(frame.loss, kind, grid[0], seed)
    evidence = frame.corridor.reindex(primary.index)
    lookup = grouped(evidence)
    dev_bank = CandidateCalibration(reference(evidence, proxy.loc["2021-01":"2021-06"].loc[lambda x: x].index).values())
    dev_days = proxy.loc["2021-07":"2021-12"].loc[lambda x: x].index
    target = sum(
        any(
            dev_bank.score_candidate(j, v).period_tail <= 0.05
            for j, v in enumerate(lookup.get(day.date(), {}).values(), 1)
        )
        for day in dev_days
    )
    counts = {}
    for threshold in grid:
        stream = primary if threshold == grid[0] else get_stream(frame.loss.loc[:"2021"], kind, threshold, seed)
        counts[threshold] = int(dev_days.isin(stream.index.normalize()).sum())
    tuned = min(grid, key=lambda v: (abs(counts[v] - target), -v if kind == "PH" else v))
    baseline = primary if tuned == grid[0] else get_stream(frame.loss, kind, tuned, seed)
    other = grouped(baseline)
    dates = proxy.loc["2022"].loc[lambda x: x].index
    bank = reference(evidence, dates)
    source_reference = reference(primary, dates)
    max_ks = float(-np.log10(ks_2samp(np.zeros(30), np.ones(30)).pvalue))
    ceilings = {"native": max_ks if kind == "KS" else None, "corridor": 125 - floor_loss}
    tag = f"{kind}-{seed}"
    detail = {}
    for label, ref in (("native", source_reference), ("corridor", bank)):
        cal = CandidateCalibration(ref.values())
        positions = max(
            1, max(map(len, ref.values())), max(map(len, grouped(primary.loc["2023":]).values()), default=0)
        )
        detail[label] = [
            {"ordinal": i, "level": level, **asdict(cal.support(level, ordinal=i, score_ceiling=ceilings[label]))}
            for level in (0.05, 0.0005)
            for i in range(1, positions + 1)
        ]
    summary = []
    daily = []
    candidate_rows = []
    cals = {k: CandidateCalibration(v.values()) for k, v in (("native", source_reference), ("corridor", bank))}
    native_lookup = grouped(primary)
    for year in (2023, 2024):
        evaluation = []
        for day, rows in frame.loc[str(year)].groupby(pd.Grouper(freq="D")):
            d = day.date()
            slots = tuple("observed" if np.isfinite(v) else "missing" for v in rows.loss)
            flags = lookup.get(d, {})
            evaluation.append(
                ValidationDay(
                    d, slots, bool(proxy.loc[day]), flags, tuple(other.get(d, {})), tuple(event_map.get(d, []))
                )
            )
            for ordinal, (slot, v) in enumerate(flags.items(), 1):
                raw = native_lookup[d][slot]
                if ceilings["native"] is not None and raw > ceilings["native"]:
                    raise ValueError("native score exceeds its declared physical ceiling")
                a = cals["native"].score_candidate(ordinal, raw)
                b = cals["corridor"].score_candidate(ordinal, v)
                candidate_rows.append(
                    {
                        "day": str(d),
                        "slot": slot,
                        "ordinal": ordinal,
                        "native": raw,
                        "corridor": v,
                        "native_candidate": a.candidate_tail,
                        "native_period": a.period_tail,
                        "candidate_tail": b.candidate_tail,
                        "period_tail": b.period_tail,
                    }
                )
        intervals = []
        for bootstrap_seed in SEEDS:
            val = validate_transfer(bank, evaluation, score_ceiling=ceilings["corridor"], seed=bootstrap_seed)
            intervals.append(
                {
                    "seed": bootstrap_seed,
                    "rate95": val.normal_rate_interval,
                    "diff90": val.burden_difference_interval,
                    "gain95": val.detection_difference_interval,
                    "equivalent": val.comparable_burden,
                    "gain": val.supported_gain,
                }
            )
        for day, row in zip(evaluation, val.days, strict=True):
            record = asdict(row)
            record.update(
                {
                    "day": str(row.day),
                    "native_slots": list(day.flags),
                    "baseline_slots": list(day.baseline_flags),
                    "episode_windows": list(day.episodes),
                    "missing_slots": [i for i, s in enumerate(day.slots) if s == "missing"],
                }
            )
            daily.append(record)
        summary.append(
            {
                "year": year,
                "normal": val.normal_days,
                "normal_alerts": val.normal_alert_days,
                "baseline_normal_alerts": val.baseline_normal_alert_days,
                "calendar": len(val.days),
                "any_alert": sum(r.first_alert is not None for r in val.days),
                "any_baseline": sum(r.baseline_alert is not None for r in val.days),
                "missing": sum(r.missing for r in val.days),
                "unsupported": sum(r.unsupported for r in val.days),
                "native_flags": sum(r.candidates for r in val.days),
                "scored": sum(r.scored for r in val.days),
                "episodes": sum(r.episodes for r in val.days),
                "possible": sum(r.native_opportunities for r in val.days),
                "native_first_hits": sum(r.native_first_hits for r in val.days),
                "retained": sum(r.retained_first_hits for r in val.days),
                "hits": sum(r.hits for r in val.days),
                "baseline_hits": sum(r.baseline_hits for r in val.days),
                "intervals": intervals,
            }
        )
    write(out / f"{tag}-days.json", daily)
    pd.DataFrame(candidate_rows).to_csv(out / f"{tag}-flags.csv", index=False)
    write(
        out / f"{tag}-reference.json",
        {k: {str(d): v for d, v in ref.items()} for k, ref in (("native", source_reference), ("corridor", bank))},
    )
    return {
        "detector": kind,
        "seed": seed,
        "support": detail,
        "tuning": {"days": len(dev_days), "target": target, "counts": counts, "chosen": tuned},
        "summary": summary,
        "seconds": perf_counter() - began,
    }


def write(path, data):
    path.write_text(json.dumps(data, allow_nan=False, indent=2, ensure_ascii=False), encoding="utf8")


def smoke():
    ref = {date(2020, 1, 1) + timedelta(days=i): [] if i < 19 else [2.0] for i in range(20)}
    support = CandidateCalibration(ref.values()).support(0.05, score_ceiling=2.0)
    assert not support.period_reachable and support.flags_at_ceiling == 1
    days = [
        ValidationDay(
            date(2021, 1, 1), ("missing", "unsupported", "observed"), True, {1: None, 2: 3.0}, (2,), ((2, 3),)
        )
    ]
    v = validate_transfer(ref, days)
    assert v.days[0].hits == 1 and v.days[0].unsupported == 1 and v.days[0].missing == 1
    assert not v.comparable_burden and v.normal_rate_interval is None


def main(smoke_only):
    smoke()
    if smoke_only:
        print("Smoke passed")
        return
    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    frame, checks = field_data(2)
    print("Loaded WT02", flush=True)
    fit = frame.loc["2020"].loc[lambda f: f.healthy_soft & f.loss.notna()]
    q90 = float(fit.loss.quantile(0.9))
    cutoff, events = early_events(frame)
    groups = frame.resample("D")
    proxy = (groups.loss.count() >= 20) & ~groups.soft_event.max()
    bands = [4, 7, 10, 13]
    counts = np.bincount(np.digitize(fit.lag_wind, bands), minlength=5)
    rare = {}
    for year in (2023, 2024):
        observed = frame.loc[str(year)].dropna(subset=["loss"])
        rare[year] = int((counts[np.digitize(observed.lag_wind, bands)] < 80).sum())
    audit = {
        "farm": "Kelmarsh",
        "turbine": 2,
        "versions": {"river": river.__version__},
        "checks": checks,
        "q90": q90,
        "episode_cutoff": cutoff,
        "rare_band_hours": rare,
        "fit_band_counts": counts.tolist(),
        "runs": [],
    }
    for kind, seed in (("PH", 75800), ("KS", 75800), ("KS", 75801)):
        audit["runs"].append(analyze(frame, kind, seed, proxy, events, q90, out))
        write(out / "audit.json", audit)
        print(kind, seed, "complete", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--smoke", action="store_true")
    main(p.parse_args().smoke)

"""Compare level and short-step amplitude with frozen historical MetroPT banks."""

import argparse
import json
import sys
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [
    str(ROOT.parent / "E33-metropt2022-phase"),
    str(ROOT.parent / "E32-metropt3-transfer"),
]
import replay as y2022
import replay_2020 as y2020

base = y2022.base
MINUTES = 60
TICKS = MINUTES * 60 // base.STEP


def adjacent_changes(values):
    return np.abs(np.diff(values, axis=0, prepend=np.full_like(values[:1], np.nan)))


def robust_magnitude(magnitude, fit_ticks):
    quartiles = np.nanquantile(magnitude[:fit_ticks], [0.25, 0.50, 0.75], axis=0)
    scale = np.maximum(quartiles[2] - quartiles[0], 0.05)
    return (magnitude - quartiles[1]) / scale


def branches(series, fit_ticks, split):
    blocks, bank, starts, proxy = split(series)
    fit_blocks = series[:fit_ticks].reshape(-1, TICKS, series.shape[1])
    paths = base.detector_paths(np.concatenate((fit_blocks, blocks)), TICKS, require_consecutive=False)
    covered = np.isfinite(blocks).mean(axis=1) >= 0.75
    return paths, len(fit_blocks), covered, bank, starts, proxy


def branch_scale(path, n_fit):
    maxima = path[:n_fit].max(axis=1)
    quantile = np.nanquantile(np.where(np.isfinite(maxima), maxima, np.nan), 0.95, axis=0)
    if not np.isfinite(quantile).all():
        raise ValueError("training cannot normalize all component paths")
    return np.maximum(quantile, 1)


def mechanism_check():
    samples = np.array([2.0, 3.0, 1.0, 5.0, 3.0, 0.0, 7.0, 2.0])[:, None]
    after = samples[3:]
    center = after.mean(axis=0)
    level_shifted = np.concatenate((samples[:3], after + 4))
    scaled = np.concatenate((samples[:3], center + 2 * (after - center)))
    steps = adjacent_changes(samples)
    np.testing.assert_allclose(adjacent_changes(level_shifted)[4:], steps[4:])
    np.testing.assert_allclose(adjacent_changes(scaled)[4:], 2 * steps[4:])
    np.testing.assert_allclose(scaled[3:].mean(), center[0])
    samples[4] = np.nan
    assert np.isnan(adjacent_changes(samples)[4:6]).all()


def replay_year(year, smoke):
    if year == "2020":
        values, mode, _, source = y2020.load()
        fit_ticks = y2020.seconds(y2020.FIT_END) // base.STEP
        fit_end = base.START + (y2020.FIT_END - y2020.START)

        def split(s):
            return (*y2020.split_windows(s, MINUTES, smoke=smoke), None)
    else:
        values, mode, source = y2022.load(True)
        fit_end = y2022.FIT_END
        fit_ticks = y2022.offset(fit_end) // base.STEP

        def split(s):
            return y2022.build_windows(s, MINUTES, smoke=smoke, include_events=True)

    started = perf_counter()
    normalized, _ = base.profile(values, np.zeros_like(mode), fit_end)
    level, n_fit, covered, bank, starts, proxy = branches(normalized, fit_ticks, split)
    level_s = perf_counter() - started
    started = perf_counter()
    modulus, _, m_covered, *_ = branches(robust_magnitude(np.abs(normalized), fit_ticks), fit_ticks, split)
    modulus_s = perf_counter() - started
    started = perf_counter()
    delta, _, d_covered, *_ = branches(robust_magnitude(adjacent_changes(normalized), fit_ticks), fit_ticks, split)
    delta_s = perf_counter() - started
    started = perf_counter()
    level_scale, delta_scale = branch_scale(level["cusum"], n_fit), branch_scale(delta["cusum"], n_fit)
    joint = np.maximum(level["cusum"] / level_scale, delta["cusum"] / delta_scale)
    joint[~np.isfinite(level["cusum"]) | ~np.isfinite(delta["cusum"])] = -np.inf
    joint_s = perf_counter() - started
    candidates = {
        "level_cusum": (level["cusum"], covered),
        "level_ewma": (level["ewma"], covered),
        "level_mean": (level["mean_6h"], covered),
        "modulus_cusum": (modulus["cusum"], m_covered),
        "delta_cusum": (delta["cusum"], d_covered),
        "delta_ewma": (delta["ewma"], d_covered),
        "joint_cusum": (joint, covered & d_covered),
    }
    frames, summaries, events, timing = [], [], [], []
    for candidate, (path, coverage) in candidates.items():
        started = perf_counter()
        path = path[n_fit:]
        for meta, frame, stats, incidents in y2020.rank(
            path, coverage, bank, starts, MINUTES, phased=False, proxy_null=proxy, daily=year == "2022"
        ):
            tags = dict(year=year, candidate=candidate, **meta)
            frames.append(frame.assign(**tags))
            if proxy is not None:
                stats.update(base.summarize(frame.loc[proxy], starts[proxy], daily=True))
                incidents = list(y2022.outcomes(frame, path[len(bank) :], starts, MINUTES, meta))
            events.extend({**tags, **event} for event in incidents)
            summaries.append({**tags, **stats})
        timing.append({"candidate": candidate, "rank_s": perf_counter() - started})
    source.update(
        level_scale=level_scale.tolist(),
        delta_scale=delta_scale.tolist(),
        fit_hours=n_fit,
        level_s=level_s,
        modulus_s=modulus_s,
        delta_s=delta_s,
        joint_extra_s=joint_s,
    )
    return pd.concat(frames, ignore_index=True), summaries, events, timing, source


def paired(frame):
    group = frame.loc[frame.scope.eq("group") & frame.proxy_null]
    keys = ["year", "level", "start_second"]
    baseline = group.loc[group.candidate.eq("level_cusum"), keys + ["available", "flag_second"]]
    merged = group.merge(baseline, on=keys, suffixes=("", "_baseline"), validate="many_to_one")
    merged["common"] = merged.available & merged.available_baseline
    merged["flag"] = merged.flag_second.notna() & merged.common
    merged["baseline_flag"] = merged.flag_second_baseline.notna() & merged.common
    return merged.groupby(["year", "candidate", "level"], as_index=False).agg(
        common=("common", "sum"),
        windows=("available", "sum"),
        baseline_windows=("available_baseline", "sum"),
        flags_common=("flag", "sum"),
        baseline_flags_common=("baseline_flag", "sum"),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    mechanism_check()
    output = ROOT / "results" / ("smoke" if args.smoke else "full")
    output.mkdir(parents=True, exist_ok=True)
    for year in ("2020", "2022"):
        frame, summaries, events, timing, source = replay_year(year, args.smoke)
        frame.to_csv(output / f"windows-{year}.csv.gz", index=False)
        pd.DataFrame(summaries).to_csv(output / f"summary-{year}.csv", index=False)
        paired(frame).to_csv(output / f"paired-{year}.csv", index=False)
        pd.DataFrame(events).to_csv(output / f"events-{year}.csv", index=False)
        pd.DataFrame(timing).to_csv(output / f"timing-{year}.csv", index=False)
        (output / f"source-{year}.json").write_text(json.dumps(source, indent=2) + "\n", encoding="utf-8")
        print(f"{year}: {len(frame):,} ranks, {len(events)} event tests", flush=True)


if __name__ == "__main__":
    main()

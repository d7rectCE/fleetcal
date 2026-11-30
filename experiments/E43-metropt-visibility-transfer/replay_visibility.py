"""Replay the fixed MetroPT visibility rule on the verified 2020 archive."""

import argparse
import gzip
import json
import platform
import sys
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [
    str(ROOT.parent / experiment) for experiment in ("E32-metropt3-transfer", "E41-metropt-observation-support")
]
import replay_2020 as source
from replay_support import POLICIES, SCOPES, bank_group, decide, previous_panel

MINUTES = 60
PROFILES = ("fixed", "mode")
PRIMARY = 0.05
COMPARATOR = "shared_sync"


def visibility_groups(paths, synchronous, coverage, bank_starts, starts, recent, selection):
    split = len(bank_starts)
    inputs = {name: bank_group(selection, name, paths, synchronous, coverage, split, recent) for name in POLICIES}
    selected = paths[:, :, selection]
    phase_bank = (bank_starts % 86400) // 21600
    phase_test = (starts % 86400) // 21600
    complete_bank = coverage[:split, selection].all(axis=1) & np.isfinite(selected[:split]).any(axis=1).all(axis=1)
    maximum = selected[:split].max(axis=(1, 2))
    clocks = {phase: np.sort(maximum[complete_bank & (phase_bank == phase)]).tolist() for phase in range(4)}
    inputs["clock_bank"] = selected[split:].max(axis=2), clocks, phase_test
    return inputs


def guard(pool, conditional, pooled_bank, categories, level):
    guarded = conditional.copy()
    guarded["available"] = pool.available & conditional.available
    guarded["tail"] = np.maximum(pool["tail"], conditional["tail"])
    guarded["flag_second"] = np.maximum(pool.flag_second, conditional.flag_second)
    np.testing.assert_array_equal(guarded.flag_second.notna(), guarded["tail"] <= level)
    return guarded, [
        {
            **category,
            "bank_pool": pooled_bank["bank"],
            "threshold": max(pooled_bank["threshold"], category["threshold"]),
            "minimum_p": max(pooled_bank["minimum_p"], category["minimum_p"]),
        }
        for category in categories
    ]


def rows_for_scope(paths, synchronous, raw_coverage, bank_starts, test_starts, recent, clean, selection, levels):
    split = len(bank_starts)
    inputs = visibility_groups(paths, synchronous, raw_coverage, bank_starts, test_starts, recent, selection)
    reported_coverage = raw_coverage[split:, selection].all(axis=1)
    for level in levels:
        results = {
            name: decide(path, banks, labels, test_starts, level, clean, reported_coverage, recent[split:])
            for name, (path, banks, labels) in inputs.items()
        }
        pool, pool_details = results[COMPARATOR]
        conditional, category_details = results["shared_sync_context"]
        results["guarded_context"] = guard(pool, conditional, pool_details[0], category_details, level)
        for policy, (decisions, banks) in results.items():
            source_path = inputs[COMPARATOR if policy == "guarded_context" else policy][0]
            yield policy, level, decisions, banks, source_path


def common_counts(data, *, addressed):
    keys = ["profile", "detector", "policy", "start_second"]
    data = data[data.proxy_null].assign(flag=lambda frame: frame.flag_second.notna())
    if addressed:
        per_window = data.groupby(keys, as_index=False).agg(
            channels=("unit", "nunique"), available=("available", "all"), flags=("flag", "sum")
        )
        if not per_window.channels.eq(len(source.SIGNALS)).all():
            raise ValueError("Address comparison requires all three intended channels")
    else:
        per_window = data.rename(columns={"flag": "flags"})
    baseline = per_window[per_window.policy == COMPARATOR][
        ["profile", "detector", "start_second", "available", "flags"]
    ]
    paired = per_window.merge(
        baseline, on=["profile", "detector", "start_second"], suffixes=("", "_baseline"), validate="many_to_one"
    )
    common = paired.available & paired.available_baseline
    paired = paired.assign(
        common=common, flags_common=paired["flags"] * common, baseline_flags_common=paired.flags_baseline * common
    )
    return paired.groupby(keys[:-1], as_index=False)[
        ["common", "flags_common", "baseline_flags_common", "available", "available_baseline"]
    ].sum()


def context_summary(groups):
    flags = groups.assign(
        release=groups.proxy_null & groups.available,
        flag=groups.proxy_null & groups.flag_second.notna(),
        day=groups.start_second // 86400,
    )
    categories = ["profile", "detector", "policy", "level", "prior_panel_75"]
    daily = flags.groupby([*categories, "day"], as_index=False)[["release", "flag", "proxy_null"]].sum()
    daily = daily.assign(day_available=daily.release.gt(0), day_flag=daily.flag.gt(0))
    return daily.groupby(categories, as_index=False)[
        ["release", "flag", "proxy_null", "day_available", "day_flag"]
    ].sum()


def run(data, mode, smoke, output):
    # Both time origins are Saturdays, so the reused bootstrap uses the same Monday boundaries.
    if source.START.day_of_week != source.base.START.day_of_week:
        raise ValueError("Calendar week origin differs from the bootstrap implementation")
    # Non-calendar keys depend only on positions and previous command, not on the origin date.
    keys = source.base.profile_keys(mode)
    fit_date = source.base.START + (source.FIT_END - source.START)
    summaries, incidents, banks, timings, groups, assigned = [], [], [], [], [], []
    first = True
    with gzip.open(output / "windows.csv.gz", "wt", compresslevel=3, encoding="utf8", newline="") as stream:
        for profile in PROFILES[:1] if smoke else PROFILES:
            started = perf_counter()
            values, _ = source.base.profile(data, keys[profile], fit_date)
            blocks, bank_starts, starts = source.split_windows(values, MINUTES, smoke=smoke)
            recent = previous_panel(data, np.r_[bank_starts, starts])
            covered = np.isfinite(blocks).mean(axis=1) >= 0.75
            paths = source.base.detector_paths(blocks, blocks.shape[1], require_consecutive=False)
            after_paths = perf_counter()
            clean = np.ones(len(starts), dtype=bool)
            for begin, end in source.EVENTS:
                clean &= (starts + MINUTES * 60 <= source.seconds(begin) - 86400) | (
                    starts >= source.seconds(end) + 86400
                )
            for name, path in paths.items():
                if smoke and name != "cusum":
                    continue
                detector = "mean_60s" if name == "mean_6h" else name
                synchronous = np.where(np.isfinite(path).all(axis=2, keepdims=True), path, -np.inf)
                for scope, unit, selection, levels in SCOPES:
                    for policy, q, decision, bank_rows, used_path in rows_for_scope(
                        path, synchronous, covered, bank_starts, starts, recent, clean, selection, levels
                    ):
                        identity = {
                            "profile": profile,
                            "detector": detector,
                            "policy": policy,
                            "scope": scope,
                            "unit": unit,
                            "level": q,
                        }
                        stats = source.base.summarize(decision, starts, daily=False)
                        summaries.append({**identity, **stats})
                        incidents.extend(
                            {**identity, **row}
                            for row in source.event_metrics(decision, used_path[:, :, None], starts, MINUTES)
                        )
                        banks.extend({**identity, **row} for row in bank_rows)
                        decision = decision.assign(**identity)
                        decision.to_csv(stream, index=False, header=first)
                        first = False
                        if scope == "group":
                            groups.append(decision)
                        elif scope == "bonferroni":
                            assigned.append(decision)
            timings.append(
                {
                    "profile": profile,
                    "prepare_paths_s": after_paths - started,
                    "rank_output_s": perf_counter() - after_paths,
                }
            )
    group = pd.concat(groups, ignore_index=True)
    for file, records in (("summary", summaries), ("events", incidents), ("banks", banks), ("timing", timings)):
        pd.DataFrame(records).to_csv(output / f"{file}.csv", index=False)
    common_counts(group[group.level == PRIMARY], addressed=False).to_csv(output / "paired.csv", index=False)
    common_counts(pd.concat(assigned, ignore_index=True), addressed=True).to_csv(
        output / "paired_address.csv", index=False
    )
    context_summary(group).to_csv(output / "context.csv", index=False)
    return len(summaries), len(incidents)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    output = ROOT / "results" / ("smoke" if args.smoke else "full")
    output.mkdir(parents=True, exist_ok=True)
    started = perf_counter()
    values, mode, _, metadata = source.load()
    after_load = perf_counter()
    summaries, incidents = run(values, mode, args.smoke, output)
    metadata.update(
        load_seconds=after_load - started,
        total_seconds=perf_counter() - started,
        python=platform.python_version(),
        numpy=np.__version__,
        pandas=pd.__version__,
    )
    (output / "manifest.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf8")
    print(f"{summaries} decision summaries and {incidents} incident rows", flush=True)


if __name__ == "__main__":
    main()

"""Compare two calibrations of the same persistent monthly score on SCADA."""

import argparse
import json
import runpy
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd
from batch_rank import PARTS, batch_table, median_trace, month_table, peak_median, smoke
from simulate_e45 import simulate

ROOT = Path(__file__).resolve().parent
E44_PATH = ROOT.parent / "E44-monthly-rank-evidence"
sys.path[:0] = [str(E44_PATH), str(ROOT.parent / "E27-segmented-month")]
from segmented_replay import E26, HORIZON, MISSING, NANO_HOUR, calendar, detector_paths, load_manifest, panel

E44 = runpy.run_path(str(E44_PATH / "run.py"), run_name="e44_summary")
LEVELS = E44["LEVELS"]
WIDTH = HORIZON // PARTS


def one_policy(farm, detector, unit, path, bank, labels, size, method, timings):
    dates, opening, ending, proxy = labels
    clock, in_event, event = E44["event_windows"](dates, opening, ending)
    n = len(dates)
    start = perf_counter()
    statistic = median_trace(path).reshape(n, HORIZON)
    observed = np.isfinite(statistic)
    ticks = np.isfinite(path.reshape(n, HORIZON))
    segments = np.isfinite(path).any(axis=2).sum(axis=1)
    lookup = batch_table(len(bank)) if method == "batch_median" else month_table(len(bank))
    g = len(bank) - np.searchsorted(bank, statistic, side="left")
    tails = lookup[g]
    assert (np.diff(tails, axis=1) <= 0).all()
    end = np.where(observed[:, -1] & (len(bank) > 0), tails[:, -1], np.nan)
    floor = np.where(observed[:, -1], lookup[0], 1.0)
    timings[f"{detector}:{method}"] = timings.get(f"{detector}:{method}", 0.0) + perf_counter() - start
    for q in LEVELS:
        rules = (("park", q),) if unit == "park" else (("model", q), ("bonferroni", q / size))
        for scope, level in rules:
            attainable = (floor <= level) & (len(bank) > 0)
            crossing = tails <= level
            flagged = crossing.any(axis=1)
            tick = np.where(flagged, crossing.argmax(axis=1) + 1, 0)
            assert np.array_equal(flagged, end <= level)
            assert np.all(ticks[np.flatnonzero(flagged), tick[flagged] - 1])
            possible = (observed & ticks & in_event.any(axis=2)).any(axis=1) & attainable
            for row, date in enumerate(dates):
                hour = int(tick[row])
                matches = in_event[row, hour - 1]
                timely = bool(hour and matches.any())
                offset = (int(clock[row, hour - 1]) - int(opening[row, matches].min())) / NANO_HOUR if timely else None
                yield {
                    "farm": farm,
                    "period": date.isoformat(),
                    "year": date.year,
                    "detector": detector,
                    "scope": scope,
                    "unit": str(unit),
                    "method": method,
                    "q_fleet_or_model": q,
                    "q": level,
                    "bank": len(bank),
                    "segment_hours": WIDTH,
                    "covered_segments": segments[row],
                    "p_floor_ideal": lookup[0],
                    "p_floor_support": floor[row],
                    "p_720": end[row],
                    "available": bool(attainable[row]),
                    "hour": hour,
                    "proxy_null": bool(proxy[row].all()),
                    "event": bool(event[row].any()),
                    "opportunity": bool(possible[row]),
                    "timely": timely,
                    "offset": offset,
                }


def run_farm(farm, spec, quick):
    start = perf_counter()
    grid = calendar(quick)
    _, dates, _, split = grid
    members, values, historical_stops, test_stops, start_event, end_event, carry = panel(farm, spec, grid, quick)
    size = len(members)
    monthly_ok = (np.isfinite(values[:split]).mean(axis=1) >= 0.60) & ~historical_stops.any(axis=1)
    proxy = (np.isfinite(values[split:]).mean(axis=1) >= 0.60) & ~test_stops.any(axis=1)
    calendar_dates = dates[split:]
    ready = ~carry.any(axis=1, keepdims=True)
    park_labels = (calendar_dates, np.where(ready, start_event, MISSING), np.where(ready, end_event, MISSING), proxy)
    slot_end = split * PARTS
    segments = values.reshape(-1, WIDTH, size)
    short_ok = np.isfinite(segments[:slot_end]).mean(axis=1) >= 0.60
    short_ok &= ~historical_stops.reshape(slot_end, WIDTH, size).any(axis=1)
    timings = {"read_and_roles": perf_counter() - start}
    start = perf_counter()
    paths = detector_paths(segments, WIDTH)
    timings["paths"] = perf_counter() - start
    rows = []
    for detector, path in paths.items():
        short_peak = path[:slot_end].max(axis=1)
        short_valid = short_ok & np.isfinite(short_peak)
        test = path[slot_end:].reshape(-1, PARTS, WIDTH, size)
        by_scope = [
            (
                "park",
                short_peak.max(axis=1),
                short_valid.all(axis=1),
                monthly_ok.all(axis=1),
                test.max(axis=3),
                park_labels,
            )
        ]
        for member, key in enumerate(members):
            labels = (
                calendar_dates,
                start_event[:, member : member + 1],
                end_event[:, member : member + 1],
                proxy[:, member : member + 1],
            )
            by_scope.append(
                (
                    key,
                    short_peak[:, member],
                    short_valid[:, member],
                    monthly_ok[:, member],
                    test[:, :, :, member],
                    labels,
                )
            )
        for unit, peaks, short_has, month_has, path_by_scope, labels in by_scope:
            short_bank = np.sort(peaks[short_has])
            monthly_stat = peak_median(peaks.reshape(split, PARTS))
            month_bank = np.sort(monthly_stat[month_has & np.isfinite(monthly_stat)])
            for method, bank in (("batch_median", short_bank), ("month_median", month_bank)):
                rows.extend(one_policy(farm, detector, unit, path_by_scope, bank, labels, size, method, timings))
    print(f"{farm}: {len(rows)} field results", flush=True)
    return rows, timings


def compare(new, base):
    keys = ["farm", "period", "detector", "scope", "unit", "q_fleet_or_model"]
    counts = []
    for method, cand in new.groupby("method"):
        for original, prior in base.groupby("method"):
            paired = cand.merge(prior, on=keys, suffixes=("", "_base"), validate="1:1")
            assert len(paired) == len(cand)
            assert (paired.proxy_null == paired.proxy_null_base).all() and (paired.event == paired.event_base).all()
            for labels, sample in paired.groupby(["farm", "detector", "scope", "q_fleet_or_model"]):
                shared = sample.available & sample.available_base
                null = shared & sample.proxy_null
                event = shared & sample.event & sample.opportunity & sample.opportunity_base
                counts.append(
                    {
                        **dict(zip(("farm", "detector", "scope", "q_fleet_or_model"), labels, strict=True)),
                        "method": method,
                        "baseline": original,
                        "shared": int(shared.sum()),
                        "common_proxy": int(null.sum()),
                        "proxy_new": int((null & sample.hour.gt(0)).sum()),
                        "proxy_base": int((null & sample.hour_base.gt(0)).sum()),
                        "common_events": int(event.sum()),
                        "timely_new": int((event & sample.timely).sum()),
                        "timely_base": int((event & sample.timely_base).sum()),
                    }
                )
    return pd.DataFrame(counts)


def plot(table, output):
    import matplotlib

    matplotlib.use("Agg")
    from matplotlib import pyplot as plt

    selected = table.query("detector == 'cusum' and scope == 'park' and q_fleet_or_model in [0.05, 0.1, 0.2]")
    methods = {
        "batch_median": "Batch median",
        "month_median": "Monthly median",
        "order_2": "2 of 5",
        "direct": "Direct maximum",
    }
    farms = sorted(selected.farm.unique())
    figure, axes = plt.subplots(2, len(farms), figsize=(10.5, 6.4), constrained_layout=True, squeeze=False)
    for j, farm in enumerate(farms):
        sample = selected[selected.farm.eq(farm)]
        for method, label in methods.items():
            part = sample[sample.method.eq(method)].sort_values("q")
            cover = part.available.gt(0)
            axes[0, j].plot(part.q, part.proxy_flags.where(cover), ".-", label=label)
            axes[1, j].plot(part.q, part.timely.where(cover), ".-")
        axes[0, j].set_title(farm)
        axes[1, j].set_xlabel("Nominal monthly level")
        for i in range(2):
            axes[i, j].set_xticks([0.05, 0.10, 0.20])
            axes[i, j].grid(alpha=0.25)
    axes[0, 0].legend(fontsize=8)
    axes[0, 0].set_ylabel("Proxy flags")
    axes[1, 0].set_ylabel("Timely matches")
    figure.suptitle("CUSUM: median of five segments over 720 h")
    figure.savefig(output / "field-cusum.png", dpi=150)
    plt.close(figure)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    smoke()
    mode = "smoke" if args.smoke else "full"
    output = ROOT / "results" / mode
    output.mkdir(parents=True, exist_ok=True)
    simulate(args.smoke).to_csv(output / "simulation.csv", index=False)
    farms = load_manifest(E26)
    data, timing = [], {}
    with ProcessPoolExecutor(max_workers=len(farms)) as executor:
        jobs = {farm: executor.submit(run_farm, farm, config, args.smoke) for farm, config in farms.items()}
        for farm, job in jobs.items():
            rows, timing[farm] = job.result()
            data.extend(rows)
    field = pd.DataFrame(data)
    base = pd.read_csv(E44_PATH / "results" / mode / "field.csv")
    comparisons = compare(field, base)
    summary = E44["summarize"](pd.concat([field, base], ignore_index=True))
    field.to_csv(output / "field.csv", index=False)
    comparisons.to_csv(output / "matched.csv", index=False)
    summary.to_csv(output / "field_summary.csv", index=False)
    E44["fleet_counts"](field).to_csv(output / "fleet_counts.csv", index=False)
    (output / "timing.json").write_text(json.dumps(timing, indent=2) + "\n", encoding="utf8")
    plot(summary[summary.epoch.eq("all")], output)


if __name__ == "__main__":
    main()

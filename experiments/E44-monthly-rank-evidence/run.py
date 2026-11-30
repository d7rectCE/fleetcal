"""Replay SCADA paths and check finite-rank merging under controlled dependence."""

import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd
from merge import EXPONENTS, attainable, monthly_ranks, power_table, smoke, trace
from scipy.stats import beta

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "E27-segmented-month"))
from segmented_replay import E26, HORIZON, MISSING, NANO_HOUR, calendar, detector_paths, load_manifest, panel

LEVELS = (0.0005, 0.05, 0.10, 0.20)
METHODS = ("order_1", "order_2", "order_3", *EXPONENTS)
SEEDS = (74400, 74401)


def upper95(flags, denominator):
    if not denominator:
        return np.nan
    return beta.ppf(0.95, flags + 1, denominator - flags) if flags < denominator else 1.0


def event_windows(dates, opening, ending):
    clock = dates.asi8[:, None] + np.arange(1, HORIZON + 1) * NANO_HOUR
    event = opening != MISSING
    in_event = clock[:, :, None] >= opening[:, None, :] - 24 * NANO_HOUR
    in_event &= event[:, None, :] & (clock[:, :, None] < ending[:, None, :])
    return clock, in_event, event


def decisions(farm, detector, unit, parts, test, bank, labels, timers, members):
    dates, opening, ending, proxy = labels
    clock, in_event, event = event_windows(dates, opening, ending)
    periods = len(dates)
    is_park = unit == "park"
    size = len(bank) + 1
    ticks_per_segment = HORIZON // parts
    start = perf_counter()
    ranks = monthly_ranks(test, bank)
    timers[f"{parts}:{detector}:rank"] = timers.get(f"{parts}:{detector}:rank", 0.0) + perf_counter() - start
    observed = ranks > 0
    covered_segments = observed[:, :, -1]
    covered = covered_segments.sum(axis=1)
    prior = np.cumsum(covered_segments, axis=1) - covered_segments
    observable = (prior[:, :, None] + observed).reshape(periods, HORIZON)
    near_event = in_event.any(axis=2)
    valid_ticks = np.isfinite(test.reshape(periods, HORIZON))
    for method in ("order_1",) if parts == 1 else METHODS:
        start = perf_counter()
        tails = trace(ranks, size, method).reshape(periods, HORIZON)
        prefix_best = attainable(observable, size, parts, method)
        timers[f"{parts}:{detector}:{method}"] = (
            timers.get(f"{parts}:{detector}:{method}", 0.0) + perf_counter() - start
        )
        ideal = float(attainable(parts, size, parts, method))
        limit = prefix_best[:, -1]
        endpoint = np.where((covered > 0) & (size > 1), tails[:, -1], np.nan)
        assert (np.diff(tails, axis=1) <= 1e-13).all()
        for q in LEVELS:
            for scope, level in (("park", q),) if is_park else (("model", q), ("bonferroni", q / members)):
                availability = (limit <= level) & (size > 1)
                crossing = (tails <= level) & (size > 1)
                flagged = crossing.any(axis=1)
                first = np.where(flagged, crossing.argmax(axis=1) + 1, 0)
                assert np.array_equal(flagged, endpoint <= level)
                assert np.all(first[flagged] <= HORIZON)
                assert np.all(valid_ticks[np.flatnonzero(flagged), first[flagged] - 1])
                opportunity = (near_event & valid_ticks & (prefix_best <= level) & (size > 1)).any(axis=1)
                for row, date in enumerate(dates):
                    hour = int(first[row])
                    matching = in_event[row, hour - 1]
                    timely = bool(hour and matching.any())
                    offset = (
                        (int(clock[row, hour - 1]) - int(opening[row, matching].min())) / NANO_HOUR if timely else None
                    )
                    yield {
                        "farm": farm,
                        "period": date.isoformat(),
                        "year": date.year,
                        "detector": detector,
                        "scope": scope,
                        "unit": unit,
                        "method": "direct" if parts == 1 else method,
                        "q_fleet_or_model": q,
                        "q": level,
                        "bank": len(bank),
                        "segment_hours": ticks_per_segment,
                        "covered_segments": int(covered[row]),
                        "p_floor_ideal": ideal,
                        "p_floor_support": float(limit[row]),
                        "p_720": endpoint[row],
                        "available": bool(availability[row]),
                        "hour": hour,
                        "proxy_null": bool(proxy[row].all()),
                        "event": bool(event[row].any()),
                        "opportunity": bool(opportunity[row]),
                        "timely": timely,
                        "offset": offset,
                    }


def run_farm(farm, spec, quick):
    started = perf_counter()
    grid = calendar(quick)
    _, starts, _, split = grid
    members, values, historical_stops, test_stops, opening, ending, carry = panel(farm, spec, grid, quick)
    proxy = (np.isfinite(values[split:]).mean(axis=1) >= 0.60) & ~test_stops.any(axis=1)
    clear = ~carry.any(axis=1, keepdims=True)
    park_roles = (starts[split:], np.where(clear, opening, MISSING), np.where(clear, ending, MISSING), proxy)
    timers = {"read_and_roles": perf_counter() - started}
    result = []
    for parts in (1, 5):
        width = HORIZON // parts
        turbine_count = len(members)
        split_slot = split * parts
        segments = values.reshape(-1, width, turbine_count)
        clean = np.isfinite(segments[:split_slot]).mean(axis=1) >= 0.60
        clean &= ~historical_stops.reshape(split_slot, width, turbine_count).any(axis=1)
        started = perf_counter()
        paths_by_detector = detector_paths(segments, width)
        timers[f"{parts}:detector_paths"] = perf_counter() - started
        for detector, paths in paths_by_detector.items():
            maxima = paths[:split_slot].max(axis=1)
            eligible = clean & np.isfinite(maxima)
            test = paths[split_slot:].reshape(-1, parts, width, turbine_count)
            joint = np.sort(maxima[eligible.all(axis=1)].max(axis=1))
            result.extend(
                decisions(farm, detector, "park", parts, test.max(axis=3), joint, park_roles, timers, turbine_count)
            )
            for idx, member in enumerate(members):
                col = slice(idx, idx + 1)
                local = np.sort(maxima[eligible[:, idx], idx])
                # Keep the fleet size separate from the local scoring path and labels.
                labels = (starts[split:], opening[:, col], ending[:, col], proxy[:, col])
                result.extend(
                    decisions(farm, detector, member, parts, test[:, :, :, idx], local, labels, timers, turbine_count)
                )
    print(f"{farm}: {len(result)} decisions", flush=True)
    return result, timers


def simulate(quick):
    draws = 1200 if quick else 40_000
    draws_alt = 300 if quick else 4000
    sizes = (151, 133, 4001)
    rows = []
    for seed in SEEDS:
        rng = np.random.default_rng(seed)
        for size in sizes:
            common = rng.integers(size, size=(draws, 1))
            stride = (np.arange(5) * size // 5)[None, :]
            scenarios = {
                "null_independent": rng.integers(1, size + 1, size=(draws, 5)),
                "null_comonotone": np.broadcast_to(common + 1, (draws, 5)),
                "null_rotating": (common + stride) % size + 1,
            }
            baseline = scenarios["null_independent"][:draws_alt]
            for name, span, rank in (
                ("single_best", 1, 1),
                ("two_best", 2, 1),
                ("all_best", 5, 1),
                ("all_second", 5, 2),
            ):
                changed = baseline.copy()
                changed[:, -span:] = rank
                scenarios[name] = changed
            for name, ranks in scenarios.items():
                for method in METHODS:
                    p = trace(ranks[:, :, None], size, method)[:, -1, -1]
                    for q in LEVELS:
                        flags = int((p <= q).sum())
                        rows.append(
                            {
                                "seed": seed,
                                "size": size,
                                "scenario": name,
                                "method": method,
                                "q": q,
                                "runs": len(p),
                                "flags": flags,
                                "rate": flags / len(p),
                                "upper95": upper95(flags, len(p)),
                                "min_p": float(attainable(5, size, 5, method)),
                                "max_e": power_table(size, EXPONENTS[method])[1] if method in EXPONENTS else np.nan,
                            }
                        )
    return pd.DataFrame(rows)


def summarize(frame):
    rows = []
    keys = ["farm", "detector", "scope", "method", "q_fleet_or_model", "q"]
    groups = pd.concat([frame.assign(epoch="all"), frame.assign(epoch=frame.year.astype(str))])
    for key, group in groups.groupby([*keys, "epoch"]):
        flag = group.hour.gt(0)
        proxy = group.proxy_null
        n = int(proxy.sum())
        f = int((flag & proxy).sum())
        rows.append(
            {
                **dict(zip([*keys, "epoch"], key, strict=True)),
                "calendar": len(group),
                "available": int(group.available.sum()),
                "proxy_windows": n,
                "proxy_flags": f,
                "proxy_rate": f / n if n else np.nan,
                "proxy_available": int((proxy & group.available).sum()),
                "proxy_iid_upper95": upper95(f, n) if key[2] == "park" else np.nan,
                "bank_min": int(group.bank.min()),
                "bank_max": int(group.bank.max()),
                "flags": int(flag.sum()),
                "events": int(group.event.sum()),
                "opportunities": int(group.opportunity.sum()),
                "timely": int(group.timely.sum()),
                "median_offset": group.loc[group.timely, "offset"].median(),
            }
        )
    return pd.DataFrame(rows)


def compare(frame):
    selection = frame[frame.scope.eq("park")]
    keys = ["farm", "detector", "q", "period"]
    source = selection[selection.method.eq("power_1_5")]
    rows = []
    for method in ("direct", "order_1", "order_2", "order_3", "power_1"):
        paired = source.merge(selection[selection.method.eq(method)], on=keys, suffixes=("", "_base"), validate="1:1")
        for key, group in paired.groupby(keys[:-1]):
            observed = group.available & group.available_base
            null = group.proxy_null & observed
            first = group.hour.gt(0)
            baseline = group.hour_base.gt(0)
            event = group.event & observed & group.opportunity & group.opportunity_base
            rows.append(
                {
                    **dict(zip(keys[:-1], key, strict=True)),
                    "base": method,
                    "shared": int(observed.sum()),
                    "common_proxy": int(null.sum()),
                    "proxy_new": int((null & first).sum()),
                    "proxy_base": int((null & baseline).sum()),
                    "common_events": int(event.sum()),
                    "timely_new": int((event & group.timely).sum()),
                    "timely_base": int((event & group.timely_base).sum()),
                }
            )
    return pd.DataFrame(rows)


def fleet_counts(frame):
    options = frame[frame.scope.eq("bonferroni")]
    monthly = (
        options.assign(proxy_flag=options.proxy_null & options.hour.gt(0))
        .groupby(["farm", "detector", "q_fleet_or_model", "method", "period"], as_index=False)
        .agg(
            proxy_labels=("proxy_null", "sum"),
            proxy_flags=("proxy_flag", "sum"),
            covered=("available", "sum"),
            members=("unit", "size"),
            any_event=("event", "any"),
        )
    )
    return monthly


def plot(summary, result_path):
    import matplotlib

    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    from matplotlib.ticker import MaxNLocator

    names = {
        "direct": "720 h",
        "order_1": "1 of 5",
        "order_2": "2 of 5",
        "order_3": "3 of 5",
        "power_1": "Power 1",
        "power_1_5": "Power 1.5",
    }
    selected = summary[
        summary.epoch.eq("all")
        & summary.scope.eq("park")
        & summary.detector.eq("cusum")
        & summary.q.isin((0.05, 0.10, 0.20))
    ]
    farms = sorted(selected.farm.unique())
    figure, axes = plt.subplots(2, len(farms), figsize=(12, 6.4), constrained_layout=True, squeeze=False)
    for col, farm in enumerate(farms):
        cells = selected[selected.farm == farm]
        for method, label in names.items():
            by_q = cells[cells.method.eq(method)].sort_values("q")
            covered = by_q.available.gt(0)
            axes[0, col].plot(by_q.q, by_q.proxy_flags.where(covered), marker=".", label=label)
            axes[1, col].plot(by_q.q, by_q.timely.where(covered), marker=".")
        axes[0, col].set_title(farm)
        axes[0, col].set(ylabel=f"Proxy flags (of {cells.proxy_windows.iloc[0]})")
        axes[1, col].set(ylabel=f"Timely flags (of {cells.events.iloc[0]})", xlabel="Nominal monthly level")
        for row in (0, 1):
            axes[row, col].set_xticks((0.05, 0.10, 0.20))
            axes[row, col].yaxis.set_major_locator(MaxNLocator(integer=True))
            axes[row, col].grid(alpha=0.25)
    axes[0, 0].legend(ncols=2, fontsize=8)
    figure.suptitle("First CUSUM decision over 720 hours\nCurves omit levels the bank cannot resolve")
    figure.savefig(result_path / "cusum-error-and-detection.png", dpi=150)
    plt.close(figure)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    smoke()
    rows, timing = [], {}
    farms = load_manifest(E26)
    with ProcessPoolExecutor(max_workers=len(farms)) as executor:
        jobs = {farm: executor.submit(run_farm, farm, spec, args.smoke) for farm, spec in farms.items()}
        for farm, job in jobs.items():
            decisions, timing[farm] = job.result()
            rows.extend(decisions)
    result_path = ROOT / "results" / ("smoke" if args.smoke else "full")
    result_path.mkdir(parents=True, exist_ok=True)
    frame = pd.DataFrame(rows)
    summary = summarize(frame)
    groups = fleet_counts(frame)
    frame.to_csv(result_path / "field.csv", index=False)
    summary.to_csv(result_path / "field_summary.csv", index=False)
    compare(frame).to_csv(result_path / "matched.csv", index=False)
    groups.to_csv(result_path / "fleet_counts.csv", index=False)
    simulate(args.smoke).to_csv(result_path / "simulation.csv", index=False)
    (result_path / "timing.json").write_text(json.dumps(timing, indent=2) + "\n", encoding="utf-8")
    plot(summary, result_path)


if __name__ == "__main__":
    main()

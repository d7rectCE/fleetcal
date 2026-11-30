"""Replay daily frozen loss monitoring on measured wind SCADA and outage logs."""

import argparse
import json
import platform
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
FORWARD = HERE.parent / "E26-wind-forward-transfer"
sys.path.insert(0, str(FORWARD))

from source import hourly_index, load_farm, load_frozen_forecast, load_manifest

# isort: split
from events import NANO_HOUR, hours_mask, interpret

from fleetcal import LossPathPolicy

PERIOD = 24
TEST_YEARS = (2023, 2024)
SEEDS = (78801, 78802)
NOMINAL = 0.05
POLICIES = (
    ("hourly", tuple(range(1, 25)), 6),
    ("three_hours", tuple(range(3, 25, 3)), 6),
    ("closing", (24,), 18),
)


def source_member(farm, turbine, standardized, events, grid):
    _, _, center, scale, _ = load_frozen_forecast(farm, turbine)
    if not standardized.index.equals(grid):
        raise ValueError(f"{farm} {turbine}: wrong hourly index")
    losses = np.abs(standardized.to_numpy() * scale + center)
    mains, any_forced, stops, _, audit = interpret(events, grid.asi8)
    valid = np.isfinite(losses).reshape(-1, PERIOD)
    healthy = ((valid & mains.reshape(-1, PERIOD)).sum(axis=-1) >= 18) & ~any_forced.reshape(-1, PERIOD).any(axis=-1)
    long = stops[(stops[:, 1] - stops[:, 0]) >= 6 * NANO_HOUR]
    long_day = hours_mask(grid.asi8, long, False).reshape(-1, PERIOD).any(axis=-1)
    if (long_day & healthy).any():
        raise ValueError("A logged forced outage cannot also be locally healthy")
    return losses.reshape(-1, PERIOD), healthy, long_day, long, audit


def score(values, ticks, minimum):
    policy = LossPathPolicy(PERIOD, ticks, minimum_targets=minimum)
    return policy, np.array(
        [
            [
                [s if s is not None else -np.inf for s in policy.scores(x if np.isfinite(x) else None for x in row)]
                for row in member
            ]
            for member in values
        ]
    )


def replay(values, healthy, development, budget, smoke):
    cutoffs, releases, baselines, support = {}, {}, [], []
    for losses, allowed in zip(values, healthy, strict=True):
        n = np.flatnonzero(allowed & development)
        n_days = len(n)
        day_mean = np.array([row[np.isfinite(row)].mean() for row in losses[n]])
        support.append(n_days)
        baselines.append(float(np.median(day_mean)) if n_days else None)
    for name, ticks, minimum in POLICIES:
        policy, paths = score(values, ticks, minimum)
        maximum = paths.max(axis=-1)
        limits = []
        for available, row, data in zip(healthy, maximum, values, strict=True):
            use = available & development
            calibration = policy.calibrate(
                ([float(x) if np.isfinite(x) else None for x in record] for record in data[use]),
                level=budget,
                null_basis="empirical",
            )
            cut = calibration.period.threshold
            if smoke:
                # All included reference days necessarily have at least 18 facts.
                rank = sum(i / (use.sum() + 1) <= budget for i in range(1, int(use.sum()) + 1))
                expected = float(np.sort(row[use])[-rank]) if rank else np.inf
                np.testing.assert_equal(cut, expected)
            limits.append(cut)
        crossed = paths > np.array(limits)[:, None, None]
        first = np.where(crossed.any(axis=-1), crossed.argmax(axis=-1) + 1, 0).astype(np.uint8)
        cutoffs[name] = [float(x) if np.isfinite(x) else None for x in limits]
        releases[name] = first
        if smoke:
            assert np.all(np.isin(first, (0, *ticks)))
            np.testing.assert_array_equal(first > 0, maximum > np.array(limits)[:, None])
    return baselines, support, cutoffs, releases


def hours_to_alarms(releases, calendar):
    utc_ns = calendar.asi8
    return {
        label: [utc_ns[row > 0] + row[row > 0].astype(np.int64) * NANO_HOUR for row in matrix]
        for label, matrix in releases.items()
    }


def measure_events(asset_ids, values, baselines, events, alarms, grid):
    left = pd.Timestamp("2023-01-01", tz="UTC").value
    right = pd.Timestamp("2025-01-01", tz="UTC").value
    rows = []
    for i, (turbine, periods, baseline) in enumerate(zip(asset_ids, events, baselines, strict=True)):
        flat = values[i].ravel()
        for start, stop in periods:
            if not left <= start < right:
                continue
            future = min(stop, start + 24 * NANO_HOUR)
            first = np.searchsorted(grid.asi8, start)
            after = np.searchsorted(grid.asi8, future - NANO_HOUR, side="right")
            measured = flat[first:after]
            valid = np.isfinite(measured)
            enough = stop <= right and valid.sum() >= 4 and 4 * valid.sum() >= 3 * len(measured)
            mae = float(measured[valid].mean()) if enough else None
            target = max(1.5 * baseline, baseline + 0.05) if baseline is not None else None
            eligible = bool(mae is not None and target is not None and mae >= target)
            hits = {}
            for name, by_turbine in alarms.items():
                times = by_turbine[i]
                index = np.searchsorted(times, start)
                actual = int(times[index]) if index < len(times) and times[index] <= future else None
                hits[name] = (actual - start) / NANO_HOUR if actual is not None else None
            rows.append(
                {
                    "turbine": turbine,
                    "year": pd.Timestamp(start, tz="UTC").year,
                    "start": pd.Timestamp(start, tz="UTC").isoformat(),
                    "end": pd.Timestamp(stop, tz="UTC").isoformat(),
                    "expected_hours": len(measured),
                    "known_hours": int(valid.sum()),
                    "assessable": bool(enough and target is not None),
                    "eligible": eligible,
                    "mae": mae,
                    "target": target,
                    "delay": hits,
                }
            )
    return rows


def rate(numerator, denominator):
    return np.divide(
        numerator, denominator, out=np.full(np.shape(numerator), np.nan, dtype=float), where=denominator > 0
    )


def numbers(values):
    return [float(x) if np.isfinite(x) else None for x in values]


def bootstrap(calendar, numerator, denominator):
    weeks = calendar.tz_localize(None).to_period("W-SUN")
    counts = pd.DataFrame(numerator).groupby(weeks).sum().to_numpy()
    exposure = pd.DataFrame(denominator).groupby(weeks).sum().to_numpy()
    outputs = {}
    for seed in SEEDS:
        rng = np.random.default_rng(seed)
        draw = rng.integers(0, len(counts), (4000, len(counts)))
        ratios = rate(counts[draw].sum(axis=1), exposure[draw].sum(axis=1))
        outputs[str(seed)] = [
            np.quantile(valid, (0.025, 0.975)).tolist() if (valid := sample[np.isfinite(sample)]).size else [None, None]
            for sample in ratios.T
        ]
    return outputs


def summarize_risk(calendar, healthy, forced, releases):
    all_healthy = healthy.all(axis=0)
    mixed = forced.any(axis=0) & healthy.any(axis=0)
    healthy_mixed = healthy & mixed
    known_alerts = (releases > 0) & healthy
    count = known_alerts.sum(axis=0)
    expected = np.column_stack((all_healthy, mixed))
    numerator = count[:, None] * expected
    return {
        "days": len(calendar),
        "global_days": int(all_healthy.sum()),
        "mixed_days": int(mixed.sum()),
        "global_count": int(count[all_healthy].sum()),
        "mixed_count": int(count[mixed].sum()),
        "park_observed": numbers(rate(numerator.sum(axis=0), expected.sum(axis=0))),
        "park_intervals": bootstrap(calendar, numerator, expected),
        "healthy_days": healthy.sum(axis=1).tolist(),
        "healthy_mixed_days": healthy_mixed.sum(axis=1).tolist(),
        "local_false": known_alerts.sum(axis=1).tolist(),
        "local_mixed_false": (known_alerts & mixed).sum(axis=1).tolist(),
        "unknown_mixed_status": int((~healthy[:, mixed] & ~forced[:, mixed]).sum()),
        "all_unclassified_days": int((~all_healthy & ~mixed).sum()),
    }


def summarize_targets(events, members, name, year=None):
    summaries = []
    for turbine in members:
        candidates = [e for e in events if e["turbine"] == turbine and (year is None or e["year"] == year)]
        eligible = [e for e in candidates if e["eligible"]]
        delays = [e["delay"][name] for e in eligible if e["delay"][name] is not None]
        summaries.append(
            {
                "events": len(candidates),
                "assessable": sum(e["assessable"] for e in candidates),
                "eligible": len(eligible),
                "hit_12h": sum(x <= 12 for x in delays),
                "hit_24h": len(delays),
                "median_delay_h": float(np.median(delays)) if delays else None,
            }
        )
    return summaries


def accept(risk, pooled, targets, thresholds, budget):
    reached = all(x is not None for x in thresholds)
    enough_normal = (
        all(s["global_days"] >= 60 and s["mixed_days"] >= 30 and min(s["healthy_days"]) >= 39 for s in risk.values())
        and min(pooled["healthy_mixed_days"]) >= 20
    )
    within_risk = all(
        all(v is not None and v <= NOMINAL for v in s["park_observed"])
        and all(
            denom > 0 and count / denom <= budget
            for count, denom in zip(s["local_false"], s["healthy_days"], strict=True)
        )
        for s in risk.values()
    ) and all(
        denom > 0 and count / denom <= budget
        for count, denom in zip(pooled["local_mixed_false"], pooled["healthy_mixed_days"], strict=True)
    )
    enough_targets = all(x["eligible"] >= 8 for x in targets)
    within_deadline = all(x["eligible"] > 0 and x["hit_24h"] / x["eligible"] >= 0.60 for x in targets)
    return {
        "attainable_ranks": reached,
        "enough_normal": enough_normal,
        "within_risk": within_risk,
        "enough_targets": enough_targets,
        "within_deadline": within_deadline,
        "passes": reached and enough_normal and within_risk and enough_targets and within_deadline,
    }


def run_farm(farm, spec, *, smoke):
    print(f"{farm}: verifying and reading the original SCADA archives", flush=True)
    grid = hourly_index(2020, 2025)
    calendar = grid[::PERIOD]
    development = calendar.year <= 2022
    rows, members = [], []
    for turbine, errors, _, events, _ in load_farm(farm, spec, smoke=smoke):
        rows.append(source_member(farm, turbine, errors, events, grid))
        members.append(turbine)
    values, healthy, forced, intervals, audits = zip(*rows, strict=True)
    values, healthy, forced = np.array(values), np.array(healthy), np.array(forced)
    budget = NOMINAL / len(spec["turbines"])
    base, support, cutoff, emissions = replay(values, healthy, development, budget, smoke)
    event_rows = measure_events(members, values, base, intervals, hours_to_alarms(emissions, calendar), grid)
    metrics = {}
    for name, first in emissions.items():
        yearly = {}
        for year in TEST_YEARS:
            chosen = calendar.year == year
            yearly[str(year)] = summarize_risk(
                calendar[chosen], healthy[:, chosen], forced[:, chosen], first[:, chosen]
            )
            yearly[str(year)]["targets"] = summarize_targets(event_rows, members, name, year)
        test = ~development
        pooled = summarize_risk(calendar[test], healthy[:, test], forced[:, test], first[:, test])
        targets = summarize_targets(event_rows, members, name)
        metrics[name] = {
            "thresholds": cutoff[name],
            "years": yearly,
            "pooled": pooled,
            "targets": targets,
            "criteria": accept(yearly, pooled, targets, cutoff[name], budget),
        }
    saved = {
        "losses": values,
        "mains_healthy": healthy,
        "forced_long": forced,
        "first": np.stack(list(emissions.values())),
        "calendar": calendar.asi8,
    }
    summary = {
        "members": members,
        "budget": budget,
        "support": support,
        "reference_mae": base,
        "journal": audits,
        "metrics": metrics,
    }
    print(f"{farm}: {len(members)} models, {len(event_rows)} eligible-duration logged events", flush=True)
    return farm, summary, saved, event_rows


def chart(results, events, output):
    fig, (mains, event) = plt.subplots(1, 2, figsize=(9.4, 3.75), layout="constrained")
    x = np.arange(len(results))
    label_rows = [sum(row["mains_rows"] for row in result["journal"]) for result in results.values()]
    usable = [sum(row["mains_valid_rows"] for row in result["journal"]) for result in results.values()]
    all_events, eligible_coverage = [], []
    end_test = pd.Timestamp("2025-01-01", tz="UTC")
    for site in results:
        rows = events.loc[events["farm"] == site]
        enough = (rows["known_hours"] >= 4) & (4 * rows["known_hours"] >= 3 * rows["expected_hours"])
        complete = pd.to_datetime(rows["end"], utc=True) <= end_test
        all_events.append(len(rows))
        eligible_coverage.append(int((enough & complete).sum()))
    for axis, data, names, title in (
        (mains, (label_rows, usable), ("Все сообщения", "С известной длительностью"), "Штатные Mains Operation"),
        (event, (all_events, eligible_coverage), ("Все остановы от 6 ч", "Достаточно измерений"), "Поздние остановы"),
    ):
        for values, shift, name in zip(data, (-0.18, 0.18), names, strict=True):
            bars = axis.bar(x + shift, values, width=0.35, label=name)
            axis.bar_label(bars, padding=2)
        axis.set_xticks(x, list(results))
        axis.set_title(title)
        axis.set_ylim(0, 1.29 * max(data[0]))
        axis.legend(loc="upper right", fontsize=8)
        axis.grid(alpha=0.2, axis="y")
    fig.savefig(output, dpi=165)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    configs = load_manifest(FORWARD)
    worker = partial(run_farm, smoke=args.smoke)
    with ProcessPoolExecutor(max_workers=len(configs)) as pool:
        futures = [pool.submit(worker, farm, spec) for farm, spec in configs.items()]
        outcomes = [result.result() for result in futures]
    if not args.smoke:
        folder = HERE / "results"
        folder.mkdir(exist_ok=True)
        summaries = {site: summary for site, summary, _, _ in outcomes}
        results = {
            "versions": {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__},
            "farms": summaries,
        }
        (folder / "summary.json").write_text(json.dumps(results, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        np.savez_compressed(
            folder / "paths.npz",
            **{f"{site}_{name}": data for site, _, arrays, _ in outcomes for name, data in arrays.items()},
        )
        table = [
            {"farm": site, **{k: v for k, v in e.items() if k != "delay"}, **e["delay"]}
            for site, _, _, events in outcomes
            for e in events
        ]
        events = pd.DataFrame(table)
        events.to_csv(folder / "events.csv", index=False)
        chart(summaries, events, folder / "comparison.png")


if __name__ == "__main__":
    main()

"""Audit the rank resolution of fixed schedules in existing field replays."""

import argparse
import json
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from time import perf_counter

import pandas as pd

from fleetcal import ScheduledFleetMonitor

HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parent
MONTH = 720 * 60 * 60
LEVELS = (0.0005, 0.05, 0.10, 0.20)


def blocks(frame, step_by_unit):
    """Split complete 720-hour blocks from the first supplied window."""
    start = int(frame.start.min())
    last_starts = frame.groupby("unit").start.max()
    if set(last_starts.index) != set(step_by_unit):
        raise ValueError("a scheduled source stream is missing")
    end = min(int(last_start) + step_by_unit[unit] for unit, last_start in last_starts.items())
    count = (end - start) // MONTH
    for month in range(count):
        first = start + month * MONTH
        yield first, frame[(frame.start >= first) & (frame.start < first + MONTH)]


def source_panels():
    metro = pd.read_csv(EXPERIMENTS / "E31-metropt-field/results/full/windows.csv.gz")
    metro = metro.query("profile == 'fixed' and detector == 'cusum' and level == 0.05").rename(
        columns={"start_second": "start", "telemetry_covered": "observed"}
    )
    metro_specs = {
        "group_10m": {"park": 10},
        "group_60m": {"park": 60},
        "local_10m": {"TP3": 10, "Oil_temperature": 10, "Motor_current": 10},
        "local_60m": {"TP3": 60, "Oil_temperature": 60, "Motor_current": 60},
        "mixed_10m_60m": {"TP3": 10, "Oil_temperature": 60, "Motor_current": 60},
    }
    for name, minutes in metro_specs.items():
        scope = "group" if "park" in minutes else "local"
        selected = metro[metro.scope.eq(scope) & metro.unit.map(minutes).eq(metro.minutes)]
        for start, month in blocks(selected, {unit: 60 * size for unit, size in minutes.items()}):
            counts = {unit: 43200 // size for unit, size in minutes.items()}
            for unit, size in minutes.items():
                expected = range(start, start + MONTH, 60 * size)
                actual = month.loc[month.unit.eq(unit), "start"].sort_values()
                if list(actual) != list(expected):
                    raise ValueError(f"MetroPT calendar is incomplete: {name} {unit} {start}")
            yield "MetroPT", "compressor", name, str(start), month, counts

    air = pd.read_csv(EXPERIMENTS / "E22-ahu-reference-span/results/decisions.csv.gz")
    air = air.query("fit_window == 'all_180' and profile == 'hour' and detector == 'cusum' and q == 0.05").copy()
    air["start"] = pd.to_datetime(air.day).astype("datetime64[s]").astype("int64")
    air = air.rename(
        columns={"unit": "installation", "channel": "unit", "path_has_score": "observed", "bank_usable": "bank"}
    )
    for (building, installation), unit in air.groupby(["building", "installation"]):
        checks = (("group_24h", ("group",)), ("local_24h", ("cooling_split", "supply_fan")))
        for name, channels in checks:
            selected = unit[unit.unit.isin(channels)]
            for start, month in blocks(selected, dict.fromkeys(channels, 86400)):
                expected = list(range(start, start + MONTH, 86400))
                for channel in channels:
                    if list(month.loc[month.unit.eq(channel), "start"].sort_values()) != expected:
                        raise ValueError(f"AHU calendar is incomplete: {building} {installation} {channel} {start}")
                yield f"AHU {building}", installation, name, str(start), month, dict.fromkeys(channels, 30)

    wind = pd.read_csv(EXPERIMENTS / "E44-monthly-rank-evidence/results/full/field.csv")
    wind = wind.query("method == 'direct' and detector == 'cusum' and q_fleet_or_model == 0.05").copy()
    wind["observed"] = wind.covered_segments > 0
    for farm, selected in wind.groupby("farm"):
        checks = (("group_720h", "park"), ("local_720h", "model"))
        for name, scope in checks:
            scoped = selected[selected.scope.eq(scope)]
            counts = dict.fromkeys(scoped.unit.unique(), 1)
            for month_id, month in scoped.groupby("period"):
                yield "SCADA", farm, name, month_id, month, counts


def maximum_slots(prices, budget):
    total = Fraction(0)
    count = 0
    for price in sorted(prices):
        total += price
        if total > budget:
            break
        count += 1
    return count


def evaluate(source, site, policy, period, month, counts):
    expected = len(counts)
    if month.groupby("unit").size().to_dict() != counts:
        raise ValueError(f"unexpected number of scheduled slots: {source} {site} {policy} {period}")
    all_prices, observed_prices, by_model = [], [], []
    for unit in counts:
        entries = month[month.unit.eq(unit)]
        supported = [
            (Fraction(1, int(bank) + 1), bool(observed))
            for bank, observed in zip(entries.bank, entries.observed)
            if bank > 0
        ]
        all_prices.extend(price for price, _ in supported)
        observed_prices.extend(price for price, observed in supported if observed)
        by_model.append(supported)

    planned = len(month)
    complete_prices = len(all_prices) == planned
    cost = float(sum(all_prices)) if complete_prices else None
    best = min(all_prices, default=None)
    for level in LEVELS:
        exact_level = Fraction(str(level))
        monitor = ScheduledFleetMonitor(
            model_weights=[Fraction(1, expected)] * expected,
            window_weights=[[Fraction(1, slots)] * slots for slots in counts.values()],
            level=level,
        )
        fixed_exact, fixed, fixed_observed = 0, 0, 0
        for model, (entries, slots) in enumerate(zip(by_model, counts.values())):
            exact_cutoff = exact_level / (expected * slots)
            cutoff = Fraction(str(monitor.window_level(model, 0)))
            if cutoff > exact_cutoff:
                raise AssertionError("configured cutoff exceeds its exact share")
            fixed_exact += sum(price <= exact_cutoff for price, _ in entries)
            fixed += sum(Fraction(str(float(price))) <= cutoff for price, _ in entries)
            fixed_observed += sum(Fraction(str(float(price))) <= cutoff and observed for price, observed in entries)
        yield {
            "source": source,
            "site": site,
            "policy": policy,
            "period": period,
            "level": level,
            "members": expected,
            "slots": planned,
            "observed": int(month.observed.sum()),
            "bank_min": int(month.bank.min()),
            "bank_max": int(month.bank.max()),
            "best_floor": float(best) if best is not None else None,
            "budget_for_all": cost,
            "fixed_exact": fixed_exact,
            "fixed": fixed,
            "fixed_observed": fixed_observed,
            "any_weights_upper": maximum_slots(all_prices, exact_level),
            "observed_any_weights_upper": maximum_slots(observed_prices, exact_level),
        }


def smoke_checks():
    for costs in ([Fraction(1, 20), Fraction(1, 25)], [Fraction(1, n) for n in (200, 30, 40, 180, 61)], []):
        for level in (Fraction(str(q)) for q in LEVELS):
            brute = max(
                len(items) for k in range(len(costs) + 1) for items in combinations(costs, k) if sum(items) <= level
            )
            if maximum_slots(costs, level) != brute:
                raise AssertionError("sorted prices disagree with exhaustive check")


def plot(summary, path):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    rows = summary[summary.level.eq(0.05)].copy()
    rows["label"] = rows.source.where(rows.source.ne("SCADA"), rows.site) + " · " + rows.policy
    rows = rows.sort_values(["source", "site", "policy"])
    figure, axis = plt.subplots(figsize=(9.2, 7), layout="constrained")
    y = range(len(rows))
    axis.barh(y, rows.observed_any_weights_upper / rows.slots, label="Best possible coverage bound")
    axis.barh(y, rows.fixed_observed / rows.slots, height=0.45, label="Fixed schedule with observed scores")
    axis.set_yticks(list(y), rows.label)
    axis.invert_yaxis()
    axis.set_xlim(0, 1)
    axis.set_xlabel("Fraction of scheduled slots")
    axis.set_title("Rank support under a shared total budget of 0.05 per 720 h")
    axis.legend(loc="lower right")
    axis.grid(axis="x", alpha=0.25)
    figure.savefig(path, dpi=160)
    plt.close(figure)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    smoke_checks()
    start = perf_counter()
    rows, seen = [], set()
    for source, site, policy, period, month, counts in source_panels():
        key = source, site, policy
        if args.smoke and key in seen:
            continue
        seen.add(key)
        rows.extend(evaluate(source, site, policy, period, month, counts))
    result = pd.DataFrame(rows)
    result["aggregate_site"] = result.site.where(result.source.eq("SCADA"), result.source)
    summary = result.groupby(["source", "aggregate_site", "policy", "level"], as_index=False).agg(
        periods=("period", "size"),
        slots=("slots", "sum"),
        observed=("observed", "sum"),
        fixed_exact=("fixed_exact", "sum"),
        fixed=("fixed", "sum"),
        fixed_observed=("fixed_observed", "sum"),
        any_weights_upper=("any_weights_upper", "sum"),
        observed_any_weights_upper=("observed_any_weights_upper", "sum"),
        budget_for_all_min=("budget_for_all", "min"),
        budget_for_all_max=("budget_for_all", "max"),
    )
    summary = summary.rename(columns={"aggregate_site": "site"})
    output = HERE / "results" / ("smoke" if args.smoke else "full")
    output.mkdir(parents=True, exist_ok=True)
    result.drop(columns="aggregate_site").to_csv(output / "periods.csv", index=False)
    summary.to_csv(output / "summary.csv", index=False)
    plot(summary, output / "resolution.png")
    (output / "metadata.json").write_text(
        json.dumps({"elapsed_s": perf_counter() - start, "rows": len(result), "summary_rows": len(summary)}) + "\n",
        encoding="utf8",
    )


if __name__ == "__main__":
    main()

"""Calibrate the complete daily loss path and replay observed mixed SCADA days."""

import argparse
import json
import platform
import runpy
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

from fleetcal import PeriodCalibration

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
E88_ROOT = HERE.parent / "E88-scada-loss-daily"
E107 = HERE.parent / "E107-scada-status-audit" / "results"
E88 = runpy.run_path(str(E88_ROOT / "replay.py"))
NANO_HOUR = E88["NANO_HOUR"]
PERIOD = E88["PERIOD"]
NOMINAL = E88["NOMINAL"]
YEARS = range(2020, 2025)
TEST = E88["TEST_YEARS"]
SCORES = E88["POLICIES"]
BANKS = ("2020-2022", "2022")


def restore(farm, members, source, flags):
    calendar = pd.DatetimeIndex(pd.to_datetime(source[f"{farm}_calendar"], unit="ns", utc=True)).as_unit("ns")
    values = source[f"{farm}_losses"][: len(members)]
    expected = len(calendar) * PERIOD * 6
    flags_by_member = np.stack(
        [np.concatenate([flags[f"{farm}_{year}_{member}_strict"] for year in YEARS]) for member in members]
    )
    assert flags_by_member.shape == (len(members), expected)
    operational = flags_by_member.reshape(*values.shape, 6).all(axis=-1)
    forced = source[f"{farm}_forced_long"][: len(members)]
    eligible = ((operational & np.isfinite(values)).sum(axis=2) >= 18) & ~forced
    return calendar, values, operational, eligible, forced


def validate_roles(calendar, healthy, forced, contract, full):
    phases = {"2020-2022": calendar.year <= 2022, **{str(y): calendar.year == y for y in TEST}}
    for name, mask in phases.items():
        observed = healthy[:, mask]
        mixed = forced[:, mask].any(axis=0) & observed.any(axis=0)
        expected = contract["roles"][name]
        np.testing.assert_array_equal(observed.sum(axis=1), expected["normal_by_asset"][: len(observed)])
        if full:
            assert mixed.sum() == expected["mixed"] and observed.all(axis=0).sum() == expected["all_normal"]


def calibrate(maximum, mask, members):
    thresholds, validation = [], []
    divisor = 20 * members
    for values, use in zip(maximum, mask, strict=True):
        sample = values[use]
        assert np.isfinite(sample).all()
        bank_size = len(sample)
        ordering = np.sort(sample)
        ranks = (bank_size + 1) // divisor
        rule = PeriodCalibration(sample, horizon=PERIOD, level=NOMINAL / members)
        cutoff = rule.threshold
        np.testing.assert_equal(cutoff, ordering[-ranks] if ranks else np.inf)
        exact_rank = bank_size - np.searchsorted(ordering, sample, side="left")
        passed = exact_rank <= bank_size // divisor
        assert passed.sum() <= bank_size // divisor
        thresholds.append(cutoff)
        validation.append({"bank": bank_size, "held_false": int(passed.sum()), "held_quota": bank_size // divisor})
    return np.asarray(thresholds), validation


def first_release(paths, limits):
    above = paths > limits[:, None, None]
    return np.where(above.any(axis=-1), above.argmax(axis=-1) + 1, 0).astype(np.uint8)


def events_for(events, members, bank_mae, alarms):
    index = {turbine: j for j, turbine in enumerate(members)}
    full_events = []
    for original in events:
        turbine = original["turbine"]
        if turbine not in index:
            continue
        j = index[turbine]
        start = pd.Timestamp(original["start"]).value
        end = min(pd.Timestamp(original["end"]).value, start + PERIOD * NANO_HOUR)
        value = original["mae"]
        threshold = max(1.5 * bank_mae[j], bank_mae[j] + 0.05)
        strong = max(2 * bank_mae[j], bank_mae[j] + 0.10)
        target = value >= threshold if value is not None else None
        assert target == original["target"]
        entry = {
            "turbine": turbine,
            "year": original["year"],
            "start": original["start"],
            "end": original["end"],
            "assessable": value is not None,
            "eligible": target is True,
            "strong": bool(value is not None and value >= strong),
            "observed_mae": value,
            "target": threshold,
            "delay": {},
            "preempted_days": {},
        }
        for policy, by_turbine in alarms.items():
            times = by_turbine[j]
            position = times.searchsorted(start)
            first = times[position] if position < len(times) and times[position] <= end else None
            entry["delay"][policy] = float((first - start) / NANO_HOUR) if first is not None else None
            daily = pd.Timedelta(days=1).value
            # A 24:00 decision occupies the previous UTC day.
            release_day = (times - 1) // daily
            relevant = ((release_day + 1) * daily >= start) & (release_day * daily < end)
            entry["preempted_days"][policy] = int((relevant & (times < start)).sum())
        full_events.append(entry)
    return full_events


def labeled_summary(calendar, known, forced, first):
    result = E88["summarize_risk"](calendar, known, forced, first)
    mixed = forced.any(axis=0) & known.any(axis=0)
    flagged = first > 0
    result["forced_mixed_alerts"] = int((flagged[:, mixed] & forced[:, mixed]).sum())
    result["unknown_mixed_alerts"] = int((flagged[:, mixed] & ~known[:, mixed] & ~forced[:, mixed]).sum())
    mixed_per_day = (flagged & known).sum(axis=0)
    result["mixed_false_dates"] = [
        {"utc_date": day.date().isoformat(), "addresses": int(count)}
        for day, count in zip(calendar[mixed], mixed_per_day[mixed], strict=True)
        if count
    ]
    return result


def event_pool(events, members, name, year=None):
    ordinary = E88["summarize_targets"](events, members, name, year=year)
    subset = [e for e in events if e["strong"] and (year is None or e["year"] == year)]
    secondary = []
    for member in members:
        selected = [e for e in subset if e["turbine"] == member]
        delay = [e["delay"][name] for e in selected if e["delay"][name] is not None]
        secondary.append({"eligible": len(selected), "hit_12h": sum(x <= 12 for x in delay), "hit_24h": len(delay)})
    return {"primary": ordinary, "strong": secondary}


def assess_bank(selected, calendar, scores, healthy, forced, contract, members, count, arrays):
    first, thresholds, audit = {}, {}, {}
    use = healthy & selected
    for name, ticks, _ in SCORES:
        paths = scores[name]
        maximum = paths.max(axis=-1)
        limits, audit[name] = calibrate(maximum, use, count)
        first[name] = first_release(paths, limits)
        np.testing.assert_array_equal(first[name] > 0, maximum > limits[:, None])
        assert np.isin(first[name], (0, *ticks)).all()
        thresholds[name] = E88["numbers"](limits)
        arrays[name + "_first"] = first[name]
        arrays[name + "_cutoff"] = limits
    events = events_for(contract["events"], members, contract["baseline_mae"], E88["hours_to_alarms"](first, calendar))
    variants = {}
    for name, release in first.items():
        results = {}
        for year in TEST:
            days = calendar.year == year
            results[str(year)] = labeled_summary(calendar[days], healthy[:, days], forced[:, days], release[:, days])
            results[str(year)]["targets"] = event_pool(events, members, name, year)
        out = calendar.year >= min(TEST)
        pooled = labeled_summary(calendar[out], healthy[:, out], forced[:, out], release[:, out])
        target = event_pool(events, members, name)
        variants[name] = {
            "years": results,
            "pooled": pooled,
            "targets": target,
            "rank_audit": audit[name],
            "cutoff": thresholds[name],
            "criteria": E88["accept"](results, pooled, target["primary"], thresholds[name], NOMINAL / count),
        }
    return {"schedules": variants, "events": events}


def evaluate(farm, contract, source, flags, smoke):
    members = contract["members"][:3] if smoke else contract["members"]
    count = len(contract["members"])
    calendar, values, operational, healthy, forced = restore(farm, members, source, flags)
    validate_roles(calendar, healthy, forced, contract, not smoke)
    early = calendar.year <= 2022
    bases = [
        float(np.median(np.nanmean(row[use & early], axis=1)))
        for row, use in zip(np.where(operational, values, np.nan), healthy, strict=True)
    ]
    np.testing.assert_allclose(bases, contract["baseline_mae"][: len(members)], rtol=0, atol=1e-15)
    scores = {name: E88["score"](values, ticks, support)[1] for name, ticks, support in SCORES}
    arrays = {"calendar": calendar.asi8, "healthy": healthy, "forced": forced}
    summary = {}
    for bank in BANKS:
        selected = early if bank == BANKS[0] else calendar.year == 2022
        assert not (selected & (calendar.year >= min(TEST))).any()
        details = {}
        summary[bank] = assess_bank(selected, calendar, scores, healthy, forced, contract, members, count, details)
        arrays.update({bank + "_" + key: value for key, value in details.items()})
    return {"members": members, "banks": summary}, arrays


def chart(results, file):
    fig, axes = plt.subplots(1, 2, figsize=(9.3, 3.5), layout="constrained", sharey=True)
    x = np.arange(4)
    labels = ("Каждый час", "Каждые 3 часа", "В конце суток")
    for ax, (farm, result) in zip(axes, results.items(), strict=True):
        main = result["banks"][BANKS[0]]["schedules"]
        for j, ((name, _, _), label) in enumerate(zip(SCORES, labels, strict=True)):
            shown = [v for row in main[name]["years"].values() for v in row["park_observed"]]
            ax.bar(x + 0.22 * (j - 1), shown, width=0.2, label=label)
        ax.set_title(farm)
        ax.set_xticks(x, ("2023\nВесь парк", "2023\nСмешанный", "2024\nВесь парк", "2024\nСмешанный"), fontsize=8)
        ax.axhline(NOMINAL, color="0.4", linestyle="--")
    axes[0].set_ylabel("Ложные адреса за сутки")
    axes[1].legend(fontsize=8)
    fig.savefig(file, dpi=145)
    plt.close(fig)


def small_checks():
    score = np.array([[[1.0, 3.0, 3.1, 5.0], [-np.inf, 1.0, 3.0, 3.0]]])
    np.testing.assert_array_equal(first_release(score, np.array([3.0])), [[3, 0]])
    n = 120
    maxima = np.arange(n, dtype=float)[None]
    limits, audit = calibrate(maxima, np.ones_like(maxima, dtype=bool), 6)
    assert limits.tolist() == [119.0]
    assert audit == [{"bank": n, "held_false": 1, "held_quota": 1}]
    calendar = pd.date_range("2023-01-01", periods=3, freq="D", tz="UTC")
    healthy = np.array([[True, True, False], [True, False, False]])
    forced = np.array([[False, False, False], [False, True, False]])
    crossed = np.array([[0, 1, 0], [1, 3, 2]])
    rows = labeled_summary(calendar, healthy, forced, crossed)
    assert rows["global_count"] == rows["mixed_count"] == rows["forced_mixed_alerts"] == 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    small_checks()
    contract = json.loads((E107 / "summary.json").read_text(encoding="utf-8"))["farms"]
    results, arrays = {}, {}
    with (
        np.load(E88_ROOT / "results/paths.npz", allow_pickle=False) as source,
        np.load(E107 / "status.npz", allow_pickle=False) as flags,
    ):
        for farm, specification in contract.items():
            results[farm], data = evaluate(farm, specification, source, flags, args.smoke)
            arrays.update({f"{farm}_{key}": value for key, value in data.items()})
    if args.smoke:
        print("Passed SCADA roles, held ranks, strict first releases and mixed days on six addresses.")
        return
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    result = {
        "versions": {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__},
        "farms": results,
    }
    (out / "summary.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    np.savez_compressed(out / "paths.npz", **arrays)
    chart(results, out / "comparison.png")


if __name__ == "__main__":
    main()

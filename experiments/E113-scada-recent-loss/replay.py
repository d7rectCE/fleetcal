"""Compare short and full-day causal losses at the same full-path budget."""

import argparse
import json
import platform
import runpy
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
import scipy

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
E110_ROOT = HERE.parent / "E110-scada-calendar-tail"
E111_ROOT = HERE.parent / "E111-scada-curtailment-loss"
E112_ROOT = HERE.parent / "E112-scada-profile-frontier"
FRONTIER = runpy.run_path(str(E112_ROOT / "frontier.py"))
E110 = FRONTIER["E110_CODE"]
E108, E88, E107 = (E110[name] for name in ("E108", "E88", "E107"))
E111 = runpy.run_path(str(E111_ROOT / "audit.py"))
HOUR = E88["NANO_HOUR"]
SPAN = 6
MIN_RECENT = 5
ABSENT = -1.0
TYPES = ("technical", "grid", "scheduled")
VARIANTS = ("prefix", "matched_prefix", "recent")
FAMILIES = ("all", "half", "wilks")


def recent_mean(values, original):
    preceding = np.pad(values, ((0, 0), (0, 0), (SPAN - 1, 0)), constant_values=np.nan)
    windows = np.lib.stride_tricks.sliding_window_view(preceding, SPAN, axis=-1)
    present = np.isfinite(windows)
    count = present.sum(axis=-1)
    available = np.isfinite(original) & (count >= MIN_RECENT)
    available[..., : SPAN - 1] = False
    mean = np.where(present, windows, 0).sum(axis=-1) / np.maximum(count, 1)
    return np.where(available, mean, -np.inf)


def paths_for(values, ticks, minimum):
    _, prefix = E88["score"](values, ticks, minimum)
    recent = recent_mean(values, prefix)
    paired = np.where(np.isfinite(recent), prefix, -np.inf)
    np.testing.assert_array_equal(np.isfinite(recent), np.isfinite(paired))
    return dict(zip(VARIANTS, (prefix, paired, recent), strict=True))


def make_releases(paths, healthy, early, regimes, support, count):
    maximum = np.maximum(paths.max(axis=-1), ABSENT)
    limits = E110["determine"](maximum, healthy, early, regimes, support, count)
    record = {}
    for name, (threshold, held) in limits.items():
        crossing = paths > threshold[..., None]
        first = np.where(crossing.any(axis=-1), crossing.argmax(axis=-1) + 1, 0).astype(np.uint8)
        np.testing.assert_equal(first > 0, maximum > threshold)
        record[name] = {"threshold": threshold, "release": first, "held": held}
    return record


def assess_extra(calendar, members, records, paths, release, ticks):
    late = calendar.year >= 2023
    grid = calendar.asi8[late, None] + np.asarray(ticks) * HOUR
    observed = np.isfinite(paths[:, late, :][..., np.asarray(ticks) - 1])
    results = []
    for original in records:
        member = original["turbine"]
        if member not in members or not original["target"]:
            continue
        j = members.index(member)
        row = dict(original)
        row["opportunity"] = {}
        row["delay"] = {}
        for deadline in (12, 24):
            [window] = FRONTIER["windows"]([row], grid, deadline)
            row["opportunity"][str(deadline)] = any(observed[j, d, lo:hi].any() for d, lo, hi in window)
        for name, matrix in release.items():
            first = matrix[j, late]
            usable = first > 0
            alarms = calendar.asi8[late][usable] + first[usable].astype(np.int64) * HOUR
            row["delay"][name] = first_delay(alarms, row)
        results.append(row)
    return results


def first_delay(alarms, event):
    start = pd.Timestamp(event["start"]).value
    end = min(pd.Timestamp(event["end"]).value, start + 24 * HOUR)
    position = alarms.searchsorted(start)
    if position < len(alarms) and alarms[position] <= end:
        return float((alarms[position] - start) / HOUR)
    return None


def score_coverage(calendar, healthy, paths):
    ready = np.isfinite(paths).any(axis=-1)
    groups = {"2020-2022": calendar.year <= 2022, **{str(y): calendar.year == y for y in (2023, 2024)}}
    return {
        label: {
            "missing_score_on_healthy": (healthy[:, phase] & ~ready[:, phase]).sum(axis=1).tolist(),
            "healthy": healthy[:, phase].sum(axis=1).tolist(),
        }
        for label, phase in groups.items()
    }


def keep_old(events, baseline, members):
    old_events = [x for x in baseline["policies"]["half"]["events"] if x["eligible"]]
    old = {(x["turbine"], x["start"]): x for x in old_events if x["turbine"] in members}
    new = {(x["turbine"], x["start"]): x for x in events if x["eligible"]}
    assert old.keys() == new.keys()
    return {
        clock: {
            str(h): [
                {"turbine": i[0], "start": i[1]}
                for i, row in old.items()
                if row["delay"][clock] is not None
                and row["delay"][clock] <= h
                and (new[i]["delay"][clock] is None or new[i]["delay"][clock] > h)
            ]
            for h in (12, 24)
        }
        for clock, _, _ in E110["SCORES"]
    }


def wt4_frontier(calendar, members, healthy, forced, paths, clock, ticks, extra, previous):
    j = members.index(4)
    late = calendar.year >= 2023
    test_calendar = calendar[late]
    grid = test_calendar.asi8[:, None] + np.asarray(ticks) * HOUR
    blocks = FRONTIER["make_blocks"](E110["groups"](test_calendar)["half"], "half_clock", len(ticks))
    rows = [x for x in extra if x["turbine"] == 4 and x["kind"] == "technical" and x["target"]]
    active = forced.any(axis=0) & healthy.any(axis=0)
    masks = healthy[j, late] & np.stack((test_calendar.year == 2023, test_calendar.year == 2024, active[late]))
    caps = masks.sum(axis=1) // (20 * len(members))
    result = {}
    for variant in ("matched_prefix", "recent"):
        result[variant] = {}
        scores = paths[variant][j][late][:, np.asarray(ticks) - 1]
        for h in (12, 24):
            cases = [
                x
                for x in previous["policies"]["half"]["events"]
                if x["turbine"] == 4 and x["eligible"] and x["delay"][clock] is not None and x["delay"][clock] <= h
            ]
            objective = FRONTIER["windows"](rows, grid, h)
            required = FRONTIER["windows"](cases, grid, h)
            result[variant][str(h)] = {
                "targets": [x["start"] for x in rows],
                "retained": [x["start"] for x in cases],
                "support": masks.sum(axis=1).tolist(),
                "quotas": caps.tolist(),
                "free": FRONTIER["optimize"](scores, blocks, objective, [], masks, caps),
                "retain_forced": FRONTIER["optimize"](scores, blocks, objective, required, masks, caps),
            }
    return result


def event_key(row):
    return row["turbine"], row["kind"], row["start"]


def farm_run(farm, source, flags, saved, status, other, previous, smoke):
    members = status["members"]
    count = len(members)
    calendar, values, _, healthy, forced = E108["restore"](farm, members, source, flags)
    assert np.isfinite(values).any() and (values[np.isfinite(values)] >= 0).all()
    E108["validate_roles"](calendar, healthy, forced, status, True)
    for label, mask in (("healthy", healthy), ("forced", forced), ("calendar", calendar.asi8)):
        np.testing.assert_array_equal(mask, saved[f"{farm}_{label}"])
    groups = {key: value for key, value in E110["groups"](calendar).items() if key != "quarter"}
    early = calendar.year <= 2022
    support = E110["support"](healthy, early, groups, count)
    variants = {name: {family: {} for family in FAMILIES} for name in VARIANTS}
    extra = {name: {} for name in VARIANTS}
    coverage = {name: {} for name in VARIANTS}
    frontier = {}
    old_events = {event_key(row): row["delay"] for row in other["events"]}
    for clock, ticks, minimum in E110["SCORES"]:
        paths = paths_for(values, ticks, minimum)
        for name, path in paths.items():
            coverage[name][clock] = score_coverage(calendar, healthy, path)
            cutoffs = make_releases(path, healthy, early, groups, support, count)
            for key, result in cutoffs.items():
                variants[name][key][clock] = result
                assert np.isin(result["release"], (0, *ticks)).all()
                if name == "prefix":
                    np.testing.assert_array_equal(result["release"], saved[f"{farm}_{key}_{clock}_release"])
                    np.testing.assert_array_equal(result["threshold"], saved[f"{farm}_{key}_{clock}_cutoff"])
            scored = assess_extra(
                calendar, members, other["events"], path, {k: r["release"] for k, r in cutoffs.items()}, ticks
            )
            if name == "prefix":
                for row in scored:
                    expected = old_events[event_key(row)]
                    np.testing.assert_equal(row["delay"], {key: expected[f"{key}/{clock}"] for key in FAMILIES})
            extra[name][clock] = {
                kind: summarize_extra([x for x in scored if x["kind"] == kind], members) for kind in TYPES
            }
        if farm == "Kelmarsh" and not smoke:
            frontier[clock] = wt4_frontier(
                calendar, members, healthy, forced, paths, clock, ticks, other["events"], previous
            )
    if smoke:
        return {}, {}
    summaries, arrays = {}, {}
    for name in VARIANTS:
        cells, saved_data = E110["outcomes"](
            calendar, healthy, forced, variants[name], groups, status, members, count, False
        )
        for key, out in cells.items():
            out["missing_old_half"] = keep_old(out["events"], previous, members)
        summaries[name] = {"policies": cells, "extra": extra[name], "coverage": coverage[name]}
        arrays.update({f"{name}_{key}": array for key, array in saved_data.items()})
    return {"members": members, "scores": summaries, "frontier": frontier}, arrays


def summarize_extra(scored, members):
    return {
        "events": scored,
        "summary": E111["tally"](scored),
        "members": {str(i): E111["tally"]([x for x in scored if x["turbine"] == i]) for i in members},
        "opportunity": {str(h): sum(row["opportunity"][str(h)] for row in scored) for h in (12, 24)},
    }


def check_small():
    data = np.arange(24, dtype=float).reshape(1, 1, -1)
    data[..., 9:11] = np.nan
    for _, ticks, n in E110["SCORES"]:
        idx = {i - 1 for i in ticks}
        path = paths_for(data, ticks, n)["recent"][0, 0]
        for j in range(24):
            last = data[0, 0, max(0, j - SPAN + 1) : j + 1]
            seen = last[np.isfinite(last)]
            enough = j + 1 >= SPAN and len(seen) >= MIN_RECENT and np.isfinite(data[..., : j + 1]).sum() >= n
            np.testing.assert_equal(path[j], seen.mean() if j in idx and enough else -np.inf)
        revised = data.copy()
        revised[..., 15:] += 1000
        np.testing.assert_array_equal(paths_for(revised, ticks, n)["recent"][0, 0, :15], path[:15])


def chart(farms, path):
    kelmarsh = farms["Kelmarsh"]["frontier"]
    _, axes = plt.subplots(1, 2, sharey=True, figsize=(10, 4), layout="constrained")
    for ax, deadline in zip(axes, ("12", "24"), strict=True):
        for i, (key, label) in enumerate((("matched_prefix", "Накопленный MAE"), ("recent", "Последние 6 ч"))):
            vals = [kelmarsh[clock][key][deadline]["retain_forced"]["hits"] for clock, _, _ in E110["SCORES"]]
            bars = ax.bar(
                np.arange(len(vals)) + (i - 0.5) * 0.30, [v if v is not None else 0 for v in vals], 0.29, label=label
            )
            ax.bar_label(bars, labels=["н/д" if v is None else str(v) for v in vals], fontsize=8, padding=3)
        ax.set_xticks(np.arange(3), ("Каждый час", "Раз в 3 ч", "Закрытие"))
        ax.set_title(f"Срок {deadline} ч")
        ax.axhline(13 if deadline == "12" else 17, color="0.35", linestyle="--", linewidth=1)
        ax.set_ylim(0, 23)
    axes[0].legend(fontsize=9)
    axes[0].set_ylabel("Максимум найденных технических целей WT4")
    plt.savefig(path, dpi=160)
    plt.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    check_small()
    status = FRONTIER["read_json"](E107 / "summary.json")
    other = FRONTIER["read_json"](E111_ROOT / "results/summary.json")
    previous = FRONTIER["read_json"](E110_ROOT / "results/summary.json")
    results, arrays = {}, {}
    with (
        np.load(E108["E88_ROOT"] / "results/paths.npz", allow_pickle=False) as source,
        np.load(E107 / "status.npz", allow_pickle=False) as flags,
        np.load(E110_ROOT / "results/paths.npz", allow_pickle=False) as saved,
    ):
        for farm, contract in status.items():
            results[farm], output = farm_run(
                farm, source, flags, saved, contract, other[farm], previous[farm], args.smoke
            )
            arrays.update({f"{farm}_{k}": v for k, v in output.items()})
            print(f"{farm}: clocks and source releases verified", flush=True)
    if args.smoke:
        return
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    versions = {
        "python": platform.python_version(),
        "numpy": np.__version__,
        "pandas": pd.__version__,
        "scipy": scipy.__version__,
    }
    (out / "summary.json").write_text(
        json.dumps({"versions": versions, "farms": results}, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    np.savez_compressed(out / "paths.npz", **arrays)
    chart(results, out / "frontier.png")


if __name__ == "__main__":
    main()

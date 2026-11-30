"""Audit measured forecast loss in additionally logged operating regimes."""

import argparse
import hashlib
import json
import platform
import runpy
from collections import defaultdict
from pathlib import Path
from zipfile import ZipFile

import matplotlib
import numpy as np
import pandas as pd
import scipy
from scipy.stats import binomtest

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
E107 = HERE.parent / "E107-scada-status-audit"
E110 = HERE.parent / "E110-scada-calendar-tail"
E110_CODE = runpy.run_path(str(E110 / "replay.py"))
E108_CODE = E110_CODE["E108"]
E88_CODE = E108_CODE["E88"]
SOURCE = runpy.run_path(str(E107 / "audit.py"))
EVENTS = runpy.run_path(str(HERE.parent / "E24-wind-logged-windows" / "events.py"))
HOUR = E88_CODE["NANO_HOUR"]
DAY = 24 * HOUR
YEARS = (2023, 2024)
LEFT = pd.Timestamp("2023-01-01", tz="UTC").value
RIGHT = pd.Timestamp("2025-01-01", tz="UTC").value
TYPES = {
    "technical": ("partial performance", "curtailment", "technical curtailment"),
    "grid": ("partial performance", "curtailment", "grid constraint curtailment"),
    "scheduled": ("scheduled maintenance", "stop", None),
}
POLICIES = ("all", "half", "wilks")


def journals(smoke):
    frames = defaultdict(list)
    files = []
    columns = EVENTS["COLUMNS"]
    for farm, year, members, path, size, checksum in SOURCE["inputs"]():
        if year not in ((2023,) if smoke else YEARS):
            continue
        with path.open("rb") as stream:
            if path.stat().st_size != size or hashlib.file_digest(stream, "md5").hexdigest() != checksum:
                raise ValueError(f"Archive differs: {path.name}")
        files.append(path.name)
        with ZipFile(path) as archive:
            index = EVENTS["member_index"](archive, farm)
            for member in members:
                frame = EVENTS["read_member"](archive, index["status", member], columns[0], columns)
                frames[farm, member].append(frame)
    return {key: pd.concat(parts, ignore_index=True).drop_duplicates() for key, parts in frames.items()}, files


def intervals(frame):
    start, stop = [
        pd.to_datetime(frame[name], utc=True, format="mixed", errors="coerce").dt.as_unit("ns")
        for name in EVENTS["COLUMNS"][:2]
    ]
    status, message, category = [frame[name].fillna("").str.strip().str.casefold() for name in EVENTS["COLUMNS"][2:]]
    valid = start.notna() & stop.gt(start)
    collapse = EVENTS["merged_intervals"]
    groups = {}
    for name, (kind, state, detail) in TYPES.items():
        mask = valid & category.eq(kind) & status.eq(state)
        if detail is not None:
            mask &= message.eq(detail)
        groups[name] = collapse(start[mask].array.asi8, stop[mask].array.asi8)
    forced = category.eq("forced outage") & status.eq("stop")
    unknown = start[forced & start.notna() & ~valid].array.asi8
    selected = forced & valid
    veto = collapse(np.r_[start[selected].array.asi8, unknown], np.r_[stop[selected].array.asi8, unknown + DAY])
    return groups, veto


def overlap(intervals, start, end):
    return bool(((intervals[:, 0] < end) & (intervals[:, 1] > start)).any())


def measured(values, hour_grid, start, end, right):
    first = np.searchsorted(hour_grid, start)
    after = np.searchsorted(hour_grid, end - HOUR, side="right")
    window = values[first:after]
    observed = window[np.isfinite(window)]
    usable = end <= right and len(observed) >= 4 and 4 * len(observed) >= 3 * len(window)
    return (float(observed.mean()) if usable else None), len(observed), len(window)


def audit_addresses(contract, calendar, values, healthy, forced, releases, frames):
    hours = (calendar.asi8[:, None] + np.arange(24) * HOUR).ravel()
    alarms = E88_CODE["hours_to_alarms"](releases, calendar)
    rows = []
    for j, (member, base, frame) in enumerate(zip(contract["members"], contract["baseline_mae"], frames, strict=True)):
        groups, veto = intervals(frame)
        for name, episodes in groups.items():
            for start, end in episodes:
                if not LEFT <= start < RIGHT or end - start < 6 * HOUR:
                    continue
                stop = min(end, start + DAY)
                first_day = np.searchsorted(calendar.asi8, start // DAY * DAY)
                after_day = np.searchsorted(calendar.asi8, -(-stop // DAY) * DAY)
                days = slice(first_day, after_day)
                excluded = []
                if overlap(veto, start, stop) or forced[j, days].any():
                    excluded.append("forced")
                if any(overlap(other, start, stop) for kind, other in groups.items() if kind != name):
                    excluded.append("other_type")
                mae = observed = possible = None
                if not excluded and end <= RIGHT:
                    mae, observed, possible = measured(values[j].ravel(), hours, start, stop, RIGHT)
                threshold = max(1.5 * base, base + 0.05)
                large = max(2 * base, base + 0.10)
                start_stamp = pd.Timestamp(start, tz="UTC")
                delay = {}
                for policy, by_turbine in alarms.items():
                    data = by_turbine[j]
                    position = data.searchsorted(start)
                    if not excluded and end <= RIGHT and position < len(data) and data[position] <= stop:
                        delay[policy] = float((data[position] - start) / HOUR)
                    else:
                        delay[policy] = None
                rows.append(
                    {
                        "turbine": member,
                        "kind": name,
                        "year": start_stamp.year,
                        "start": start_stamp.isoformat(),
                        "end": pd.Timestamp(end, tz="UTC").isoformat(),
                        "outside_archive": bool(end > RIGHT),
                        "excluded": excluded,
                        "normal_label_days": int(healthy[j, days].sum()),
                        "mae": mae,
                        "observed_hours": observed,
                        "possible_hours": possible,
                        "target": bool(mae is not None and mae >= threshold),
                        "strong": bool(mae is not None and mae >= large),
                        "delay": delay,
                    }
                )
    return rows


def tally(rows):
    isolated = [x for x in rows if not x["excluded"]]
    targets = [x for x in isolated if x["target"]]
    strong = [x for x in targets if x["strong"]]
    results = {}
    for policy in rows[0]["delay"] if rows else ():
        results[policy] = {}
        for label, group in (("primary", targets), ("strong", strong)):
            delays = [row["delay"][policy] for row in group if row["delay"][policy] is not None]
            horizon = {}
            for deadline in (12, 24):
                hits = sum(delay <= deadline for delay in delays)
                ci = binomtest(hits, len(group)).proportion_ci() if group else None
                horizon[str(deadline)] = {"hits": hits, "iid_ci95": [ci.low, ci.high] if ci is not None else None}
            results[policy][label] = horizon
    return {
        "long": len(rows),
        "excluded_forced": sum("forced" in x["excluded"] for x in rows),
        "excluded_other": sum("other_type" in x["excluded"] for x in rows),
        "isolated": len(isolated),
        "outside_archive": sum(x["outside_archive"] for x in isolated),
        "measured": sum(x["mae"] is not None for x in isolated),
        "targets": len(targets),
        "strong": len(strong),
        "target_dates": len({x["start"][:10] for x in targets}),
        "isolated_with_normal_day": sum(x["normal_label_days"] > 0 for x in isolated),
        "target_with_normal_day": sum(x["normal_label_days"] > 0 for x in targets),
        "policies": results,
    }


def summarize(rows, members):
    result = {}
    for kind in TYPES:
        selected = [x for x in rows if x["kind"] == kind]
        result[kind] = {
            "overall": tally(selected),
            "years": {str(y): tally([x for x in selected if x["year"] == y]) for y in YEARS},
            "members": {str(m): tally([x for x in selected if x["turbine"] == m]) for m in members},
        }
    return result


def check_small():
    combine = EVENTS["merged_intervals"]
    np.testing.assert_array_equal(combine([2, 4, 9], [4, 7, 10]), [[2, 7], [9, 10]])
    assert overlap(combine([2], [4]), 3, 6) and not overlap(combine([2], [4]), 4, 5)
    grid = np.arange(12) * HOUR
    sample = np.arange(12, dtype=float)
    assert measured(sample, grid, HOUR + 1, 8 * HOUR, 12 * HOUR) == (4.5, 6, 6)
    sample[3:5] = np.nan
    assert measured(sample, grid, HOUR + 1, 8 * HOUR, 12 * HOUR) == (None, 4, 6)


def chart(farms, output):
    _, panels = plt.subplots(1, 2, figsize=(10, 4), sharey=True, layout="constrained")
    largest = max(entry["overall"]["isolated"] for farm in farms.values() for entry in farm["types"].values())
    for panel, (farm, result) in zip(panels, farms.items(), strict=True):
        x = np.arange(len(TYPES))
        records = [result["types"][kind]["overall"] for kind in TYPES]
        for j, (field, label) in enumerate(
            (("isolated", "Изолированные эпизоды"), ("measured", "Измеренный MAE"), ("targets", "Порог MAE"))
        ):
            bars = panel.bar(x + (j - 1) * 0.24, [r[field] for r in records], 0.23, label=label)
            panel.bar_label(bars, fontsize=8, padding=2)
        panel.set_title(farm)
        panel.set_xticks(x, ("Техническое\nограничение", "Сетевое\nограничение", "Плановое\nобслуживание"))
        panel.set_ylim(0, max(1, 1.18 * largest))
    panels[0].set_ylabel("Эпизоды")
    panels[0].legend(fontsize=8)
    plt.savefig(output, dpi=160)
    plt.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    check_small()
    frames, files = journals(args.smoke)
    status = SOURCE["metadata"](E107 / "results/summary.json")["farms"]
    results = {}
    with (
        np.load(E108_CODE["E88_ROOT"] / "results/paths.npz", allow_pickle=False) as source,
        np.load(E110 / "results/paths.npz", allow_pickle=False) as saved,
    ):
        for farm, contract in status.items():
            calendar = pd.to_datetime(saved[f"{farm}_calendar"], utc=True, unit="ns").as_unit("ns")
            assert np.array_equal(calendar.asi8, source[f"{farm}_calendar"])
            prefix = [frames[farm, member] for member in contract["members"]]
            releases = {
                f"{policy}/{clock}": saved[f"{farm}_{policy}_{clock}_release"]
                for policy in POLICIES
                for clock, _, _ in E108_CODE["SCORES"]
            }
            rows = audit_addresses(
                contract,
                calendar,
                source[f"{farm}_losses"],
                saved[f"{farm}_healthy"],
                saved[f"{farm}_forced"],
                releases,
                prefix,
            )
            results[farm] = {"events": rows, "types": summarize(rows, contract["members"])}
    if args.smoke:
        print("Passed repeated intervals, complete hours, archive identities and two 2023 farms.")
        return
    output = HERE / "results"
    output.mkdir(exist_ok=True)
    record = {
        "versions": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "scipy": scipy.__version__,
        },
        "inputs": files,
        "farms": results,
    }
    (output / "summary.json").write_text(json.dumps(record, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    chart(results, output / "coverage.png")


if __name__ == "__main__":
    main()

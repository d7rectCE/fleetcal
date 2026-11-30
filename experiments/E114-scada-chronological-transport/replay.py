"""Replay the fixed E113 policy on a temporally earlier SCADA split."""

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

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
E113_ROOT = HERE.parent / "E113-scada-recent-loss"
E113 = runpy.run_path(str(E113_ROOT / "replay.py"))
E110, E108, E88, E107, E111 = (E113[k] for k in ("E110", "E108", "E88", "E107", "E111"))
EVENTS = E111["EVENTS"]
E03 = E111["SOURCE"]["E03"]
HOUR = E113["HOUR"]
DAY = HOUR * 24
LEFT = pd.Timestamp("2021-01-01", tz="UTC").value
RIGHT = pd.Timestamp("2023-01-01", tz="UTC").value
FOLDS = {"fixed_2020": (2020, (2021, 2022)), "through_2021": (2021, (2022,))}
TYPES = ("forced", *E113["TYPES"])


def load_journals(metadata, status, smoke):
    collected = defaultdict(list)
    filenames = []
    columns = EVENTS["COLUMNS"]
    years = (2019,) if smoke else range(2019, 2023)
    for farm, spec in status.items():
        members = spec["members"][:1] if smoke else spec["members"]
        for year in years:
            present = set()
            for name, size, expected in metadata[farm]["files"][str(year)]:
                path = E03 / "data" / name
                with ZipFile(path) as archive:
                    index = EVENTS["member_index"](archive, farm)
                    selected = [m for m in members if ("status", m) in index]
                    if not selected:
                        continue
                    with path.open("rb") as stream:
                        if path.stat().st_size != size or hashlib.file_digest(stream, "md5").hexdigest() != expected:
                            raise ValueError(f"Unexpected archive identity: {name}")
                    filenames.append(name)
                    for m in selected:
                        assert m not in present
                        frame = EVENTS["read_member"](archive, index["status", m], columns[0], columns)
                        collected[farm, m].append(frame)
                        present.add(m)
            assert present == set(members)
    tables = {key: pd.concat(parts, ignore_index=True).drop_duplicates() for key, parts in collected.items()}
    return tables, filenames


def early_events(tables, farm, members, calendar, values, healthy, forced, baselines):
    grid = (calendar.asi8[:, None] + np.arange(24) * HOUR).ravel()
    records = []
    for j, (member, baseline) in enumerate(zip(members, baselines, strict=True)):
        table = tables[farm, member]
        extra, veto = E111["intervals"](table)
        _, _, stops, _, _ = EVENTS["interpret"](table, grid)
        length = stops[:, 1] - stops[:, 0]
        long_forced = stops[length >= 6 * HOUR]
        forced_days = EVENTS["hours_mask"](grid, long_forced, False).reshape(-1, 24).any(axis=1)
        np.testing.assert_array_equal(forced_days, forced[j], err_msg=f"{farm} WT{member} forced-day mask")
        for kind, episodes in {"forced": long_forced, **extra}.items():
            for start, stop in episodes:
                if not LEFT <= start < RIGHT or stop - start < 6 * HOUR:
                    continue
                end = min(stop, start + DAY)
                first_day = np.searchsorted(calendar.asi8, start // DAY * DAY)
                after_day = np.searchsorted(calendar.asi8, -(-end // DAY) * DAY)
                days = slice(first_day, after_day)
                blocked = []
                if kind != "forced":
                    overlaps = E111["overlap"]
                    if forced[j, days].any() or overlaps(veto, start, end):
                        blocked.append("forced")
                    if any(overlaps(other, start, end) for k, other in extra.items() if k != kind):
                        blocked.append("other_type")
                mae, seen, possible = None, None, None
                if not blocked and stop <= RIGHT:
                    mae, seen, possible = E111["measured"](values[j].ravel(), grid, start, end, RIGHT)
                threshold = max(1.5 * baseline, baseline + 0.05)
                strong = max(2.0 * baseline, baseline + 0.10)
                stamp = pd.Timestamp(start, tz="UTC")
                records.append(
                    {
                        "turbine": member,
                        "kind": kind,
                        "year": stamp.year,
                        "start": stamp.isoformat(),
                        "end": pd.Timestamp(stop, tz="UTC").isoformat(),
                        "excluded": blocked,
                        "outside_archive": bool(stop > RIGHT),
                        "normal_label_days": int(healthy[j, days].sum()),
                        "mae": mae,
                        "possible_hours": possible,
                        "observed_hours": seen,
                        "target": bool(mae is not None and mae >= threshold),
                        "strong": bool(mae is not None and mae >= strong),
                    }
                )
    return records


def target_detection(events, members, calendar, emissions, threshold, path, ticks, year_set):
    test = np.isin(calendar.year, year_set)
    times = E88["hours_to_alarms"]({"check": emissions[:, test]}, calendar[test])["check"]
    grid = calendar.asi8[test, None] + np.asarray(ticks) * HOUR
    reachable = np.isfinite(threshold[:, test, None]) & np.isfinite(path[:, test][..., np.asarray(ticks) - 1])
    position = {member: i for i, member in enumerate(members)}
    rows = []
    for row in events:
        if row["year"] not in year_set:
            continue
        j = position[row["turbine"]]
        valid_event = not row["excluded"] and not row["outside_archive"]
        delay = E113["first_delay"](times[j], row) if valid_event else None
        opportunity = {}
        for deadline in (12, 24):
            [window] = E113["FRONTIER"]["windows"]([row], grid, deadline)
            opportunity[str(deadline)] = valid_event and any(
                reachable[j, day, first:stop].any() for day, first, stop in window
            )
        rows.append({**row, "delay": {"check": delay}, "opportunity": opportunity})
    summaries = {}
    for key in TYPES:
        selected = [row for row in rows if row["kind"] == key]
        item = E113["summarize_extra"](selected, members)
        item["opportunity"] = {
            str(h): sum(row["target"] and row["opportunity"][str(h)] for row in selected) for h in (12, 24)
        }
        summaries[key] = item
    return summaries


def evaluate_risk(calendar, healthy, forced, release, threshold, kinds, members, test_years):
    wanted = np.isin(calendar.year, test_years)
    by_year = {}
    for y in test_years:
        chosen = calendar.year == y
        risk = E108["labeled_summary"](calendar[chosen], healthy[:, chosen], forced[:, chosen], release[:, chosen])
        risk["with_threshold"] = ((np.isfinite(threshold) & healthy)[:, chosen]).sum(axis=1).tolist()
        by_year[str(y)] = risk
    pooled = E108["labeled_summary"](calendar[wanted], healthy[:, wanted], forced[:, wanted], release[:, wanted])
    forced_events = [kinds["forced"]["members"][str(m)] for m in members]
    minimal_targets = [
        {
            "eligible": row["targets"],
            "hit_24h": row["policies"].get("check", {}).get("primary", {}).get("24", {}).get("hits", 0),
        }
        for row in forced_events
    ]
    cutoff_ready = [1 if row.all() else None for row in np.isfinite(threshold[:, wanted])]
    criteria = E88["accept"](by_year, pooled, minimal_targets, cutoff_ready, 0.05 / len(members))
    return {"years": by_year, "pooled": pooled, "criteria": criteria}


def comparison(scores, kinds, clock="three_hours", policy="half"):
    base = scores["prefix"][clock][policy]
    recent = scores["recent"][clock][policy]
    check = {
        "attainable_ranks": recent["risk"]["criteria"]["attainable_ranks"],
        "within_risk": recent["risk"]["criteria"]["within_risk"],
    }
    differences = {}
    for kind in kinds:
        differences[kind] = {}
        for h in (12, 24):
            a, b = [
                {
                    (r["turbine"], r["start"])
                    for r in group["targets"][kind]["events"]
                    if r["target"] and r["delay"]["check"] is not None and r["delay"]["check"] <= h
                }
                for group in (base, recent)
            ]
            differences[kind][str(h)] = {
                "lost": sorted(a - b),
                "gained": sorted(b - a),
            }
    check["keeps_forced"] = all(not r["lost"] for r in differences["forced"].values())
    check["adds_forced_or_service"] = any(
        r["gained"] for kind in ("forced", "scheduled") for r in differences[kind].values()
    )
    check["descriptive_pass"] = all(check.values())
    return {"criterion": check, "changes": differences}


def bank_report(farm, label, support):
    brief = {}
    for group, rows in support.items():
        brief[group] = [
            {
                "min_days": min(row["bank"]),
                "max_days": max(row["bank"]),
                "marginal_ready": sum(x > 0 for x in row["marginal_rank"]),
                "wilks_ready": sum(x > 0 for x in row["fixed_rank"]),
            }
            for row in rows
        ]
    print(f"{farm} {label}: {brief}", flush=True)
    return brief


def evaluate(farm, status, tables, source, flags, smoke):
    members = status["members"]
    calendar, values, operational, healthy, forced = E108["restore"](farm, members, source, flags)
    E108["validate_roles"](calendar, healthy, forced, status, True)
    early = calendar.year <= 2022
    calendar, values, operational = calendar[early], values[:, early], operational[:, early]
    healthy, forced = healthy[:, early], forced[:, early]
    training = calendar.year == 2020
    baselines = [
        float(np.median(np.nanmean(np.where(use, data, np.nan)[eligible & training], axis=1)))
        for data, use, eligible in zip(values, operational, healthy, strict=True)
    ]
    designs = {}
    groups = {name: group for name, group in E110["groups"](calendar).items() if name in ("all", "half")}
    members_count = len(members)
    for label, (past_end, years) in FOLDS.items():
        past = calendar.year <= past_end
        assert not (past & np.isin(calendar.year, years)).any()
        support = E110["support"](healthy, past, groups, members_count)
        designs[label] = {"past": past, "test": years, "support": support, "brief": bank_report(farm, label, support)}
    if smoke:
        return {}, {}
    events = early_events(tables, farm, members, calendar, values, healthy, forced, baselines)
    detailed = {}
    arrays = {
        f"{farm}_{name}": array
        for name, array in (("calendar", calendar.asi8), ("healthy", healthy), ("forced", forced))
    }
    for label, design in designs.items():
        test = design["test"]
        past = design["past"]
        out = {k: {} for k in E113["VARIANTS"]}
        for clock, ticks, minimum in E110["SCORES"]:
            paths = E113["paths_for"](values, ticks, minimum)
            for variant, path in paths.items():
                board = out[variant][clock] = {}
                policies = E113["make_releases"](path, healthy, past, groups, design["support"], members_count)
                for policy, item in policies.items():
                    first, threshold = item["release"], item["threshold"]
                    kinds = target_detection(events, members, calendar, first, threshold, path, ticks, test)
                    risk = evaluate_risk(calendar, healthy, forced, first, threshold, kinds, members, test)
                    board[policy] = {"targets": kinds, "risk": risk, "rank_record": item["held"]}
                    for key, data in (("first", first), ("cutoff", threshold)):
                        arrays[f"{farm}_{label}_{variant}_{clock}_{policy}_{key}"] = data
        detailed[label] = {
            "test": test,
            "support": design["support"],
            "scores": out,
            "contrast": comparison(out, TYPES),
        }
        print(f"{farm} {label}: completed all scheduled policies", flush=True)
    return {"members": members, "baseline_mae": baselines, "events": events, "folds": detailed}, arrays


def check_small():
    E113["check_small"]()
    e = {"start": "2021-01-01T18:00:00Z", "end": "2021-01-02T01:00:00Z"}
    base = pd.Timestamp("2021-01-01", tz="UTC").value
    assert E113["first_delay"](np.array([base + 24 * HOUR]), e) == 6.0
    a = np.arange(120, dtype=float)[None, :]
    assert np.isinf(E108["calibrate"](a, np.ones_like(a, dtype=bool), 7)[0][0])
    assert np.isfinite(E108["calibrate"](a, np.ones_like(a, dtype=bool), 6)[0][0])


def chart(farms, path):
    _, panels = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
    for ax, (farm, result) in zip(panels, farms.items(), strict=True):
        primary = result["folds"]["fixed_2020"]["scores"]
        ax.set_title(farm)
        labels = ("Общие\n2021", "Смешанные\n2021", "Общие\n2022", "Смешанные\n2022")
        for i, (variant, label) in enumerate((("prefix", "Накопленный MAE"), ("recent", "Последние 6 ч"))):
            risk = primary[variant]["three_hours"]["half"]["risk"]["years"]
            stats = [
                (y[k], y[n])
                for y in risk.values()
                for k, n in (("global_count", "global_days"), ("mixed_count", "mixed_days"))
            ]
            bars = ax.bar(np.arange(4) + (i - 0.5) * 0.30, [a / b if b else 0 for a, b in stats], 0.29, label=label)
            ax.bar_label(bars, labels=[f"{a}/{b}" if b else "н/д" for a, b in stats], padding=2, fontsize=8)
        ax.axhline(0.05, color="0.35", linestyle="--", linewidth=1)
        ax.set_xticks(np.arange(4), labels)
        ax.set_ylim(0, ax.get_ylim()[1] * 1.25)
    panels[0].set_ylabel("Ложные адреса за сутки")
    panels[1].legend(fontsize=8)
    plt.savefig(path, dpi=160)
    plt.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    check_small()
    status = E111["SOURCE"]["metadata"](E107 / "summary.json")["farms"]
    metadata = E111["SOURCE"]["metadata"](E03 / "archives.json")
    tables, inputs = load_journals(metadata, status, args.smoke)
    farms, arrays = {}, {}
    with (
        np.load(E108["E88_ROOT"] / "results/paths.npz", allow_pickle=False) as source,
        np.load(E107 / "status.npz", allow_pickle=False) as flags,
    ):
        for farm, spec in status.items():
            farms[farm], data = evaluate(farm, spec, tables, source, flags, args.smoke)
            arrays.update(data)
    if args.smoke:
        return
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    record = {
        "versions": {
            "python": platform.python_version(),
            "pandas": pd.__version__,
            "numpy": np.__version__,
            "scipy": scipy.__version__,
        },
        "inputs": inputs,
        "farms": farms,
    }
    (out / "summary.json").write_text(json.dumps(record, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    np.savez_compressed(out / "paths.npz", **arrays)
    chart(farms, out / "risk.png")


if __name__ == "__main__":
    main()

"""Test fixed wind categories as the conditioning variable for E127 banks."""

import argparse
import json
import runpy
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
E128 = runpy.run_path(str(HERE.parent / "E128-null-bank-transfer/replay.py"))
E127, E124, E122, E120, E115, E113, E110, E108, E107, E114, E116 = (
    E128[k] for k in ("E127", "E124", "E122", "E120", "E115", "E113", "E110", "E108", "E107", "E114", "E116")
)
FOLDS = {"early": (2020, 2021, (2022,)), "late": (2021, 2022, (2023, 2024))}


def wind_categories(wind):
    return np.where(np.isfinite(wind), (wind >= 10).astype(int), -1)


def conditional_bank(paths, roles, context, ticks, divisor):
    threshold = np.full(paths.shape[:2], np.inf)
    rank = []
    for address, (score, healthy, regime) in enumerate(zip(paths, roles, context, strict=True)):
        maximum = score.max(axis=-1)
        for category in (0, 1):
            belongs = regime == category
            sample = np.sort(maximum[healthy & belongs])
            n = len(sample)
            places = (n + 1) // divisor
            ready = bool(places and np.isfinite(sample[-places]))
            if ready:
                value = sample[-places]
                threshold[address, belongs] = value
                ranks = 1 + n - np.searchsorted(sample, maximum[belongs], side="left")
                np.testing.assert_array_equal(maximum[belongs] > value, ranks * divisor <= n + 1)
            rank.append({"address": address, "group": category, "n": n, "places": places, "ready": ready})
    first = E127["first_crossing"](paths, threshold, ticks)
    assert not np.any((first > 0) & (context < 0))
    return first, threshold, rank


def target_coverage(path, threshold, calendar, ticks, events, members, test_years):
    valid = np.isfinite(path) & np.isfinite(threshold[..., None])
    valid &= np.isin(calendar.year, test_years)[None, :, None]
    hour = pd.Timedelta(hours=1).value
    review = calendar.asi8[:, None] + ticks * hour
    coverage = []
    for item in events:
        if not item["target"] or item["excluded"] or item["outside_archive"]:
            continue
        address = members.index(item["turbine"])
        start = pd.Timestamp(item["start"]).value
        end = pd.Timestamp(item["end"]).value
        inside = review >= start
        ready = {
            str(h): bool(np.any(valid[address] & inside & (review <= min(end, start + h * hour)))) for h in (12, 24)
        }
        coverage.append({"turbine": item["turbine"], "start": item["start"], "kind": item["kind"], "available": ready})
    return coverage


def audit_cell(paths, calendar, members, healthy, forced, events, years, ticks, fitted):
    first, threshold, rank = fitted
    events = E120["scada_findings"](events, first, calendar, years, members)
    targets = E115["summarize"](events, members)
    risk = E114["evaluate_risk"](calendar, healthy, forced, first, threshold, targets, members, years)
    test = np.isin(calendar.year, years)
    mixed = forced.any(axis=0) & healthy.any(axis=0)
    normal = healthy & test
    supported = np.isfinite(threshold)
    coverage = {
        "normal": normal.sum(axis=1).tolist(),
        "normal_unavailable": (normal & ~supported).sum(axis=1).tolist(),
        "mixed": (normal & mixed).sum(axis=1).tolist(),
        "mixed_unavailable": (normal & mixed & ~supported).sum(axis=1).tolist(),
        "events": target_coverage(paths, threshold, calendar, ticks, events, members, years),
    }
    return {"events": events, "targets": targets, "risk": risk, "rank": rank, "coverage": coverage}


def assess(farm, members, calendar, losses, healthy, forced, wind, events, fold, base, controls, saved, smoke):
    early, late, years = FOLDS[fold]
    first_role = calendar.year == early
    second_role = calendar.year == late
    test = np.isin(calendar.year, years)
    assert not np.any((first_role | second_role) & test)
    divisor = len(members) * 20
    context = wind_categories(wind)
    modes, schedules = E110["groups"](calendar), {}
    for clock, reviews, minimum in E110["SCORES"]:
        ticks = np.asarray(reviews)
        reset = E113["paths_for"](losses, reviews, minimum)["recent"]
        paths = E122["scada_carry"](losses, reset, calendar, reviews)[..., ticks - 1]
        options = {}
        for label, groups in (("all", modes["all"]), ("half", modes["half"])):
            prior_a = E128["fit"](paths, healthy & first_role, groups, ticks, divisor)
            prior_b = E128["fit"](paths, healthy & second_role, groups, ticks, divisor)
            options[label] = E127["intersection"](paths, prior_a, prior_b, ticks)
            if fold == "early":
                key = f"{farm}_{clock}_{label}_intersection"
                np.testing.assert_array_equal(options[label][0], controls[f"{key}_first"])
                np.testing.assert_array_equal(options[label][1], controls[f"{key}_threshold"])
        if fold == "late":
            key = f"{farm}_{clock}_intersection"
            np.testing.assert_array_equal(options["half"][0], controls[f"{key}_first"])
            np.testing.assert_array_equal(options["half"][1], controls[f"{key}_threshold"])
        left = conditional_bank(paths, healthy & first_role, context, ticks, divisor)
        right = conditional_bank(paths, healthy & second_role, context, ticks, divisor)
        options["wind_intersection"] = E127["intersection"](paths, left, right, ticks)
        options["wind_pooled"] = conditional_bank(paths, healthy & (first_role | second_role), context, ticks, divisor)
        if smoke:
            continue
        cells = {}
        for label, fitted in options.items():
            cells[label] = audit_cell(paths, calendar, members, healthy, forced, events, years, ticks, fitted)
            key = f"{farm}_{fold}_{clock}_{label}"
            saved[f"{key}_first"], saved[f"{key}_threshold"] = fitted[:2]
        found = cells["wind_intersection"]
        np.testing.assert_array_equal(
            [row["delay"]["check"] for row in cells["half"]["events"]],
            [row["delay"]["check"] for row in base[clock]["events"]],
        )
        change = E120["E119"]["scada_delta"](cells["half"]["events"], found["events"])
        schedules[clock] = {
            "policies": cells,
            "changes": change,
            "observed_risk": found["risk"]["criteria"]["within_risk"],
            "retains": all(not row["target"]["lost"] for row in change["forced"].values()),
            "adds_24h": bool(change["forced"]["24"]["target"]["added"]),
        }
    return {"schedules": schedules, "unknown_test_days": ((context < 0) & test).sum(axis=1).tolist()}


def checks():
    np.testing.assert_array_equal(wind_categories(np.array([np.nan, 9.9, 10.0, 10.1])), [-1, 0, 1, 1])
    path = np.array([[[0.0], [2.0], [3.0], [4.0]]])
    context = np.array([[0, 0, 1, -1]])
    first, threshold, rows = conditional_bank(path, np.array([[True, False, True, False]]), context, np.array([1]), 2)
    np.testing.assert_array_equal(first, [[0, 1, 0, 0]])
    assert rows[0]["ready"] and rows[1]["ready"] and np.isinf(threshold[0, -1])
    first, *_ = conditional_bank(path, np.zeros(context.shape, bool), context, np.array([1]), 2)
    assert not first.any()


def additional_wind(members, calendar):
    path = E114["E03"] / "results"
    expected = np.repeat(calendar.asi8, 24) + np.tile(np.arange(24), len(calendar)) * pd.Timedelta(hours=1).value
    records = []
    for member in members:
        file = path / f"Penmanshiel_{member:02d}.csv.gz"
        frame = pd.read_csv(file, usecols=["utc_hour", "lag_wind"], parse_dates=["utc_hour"], index_col="utc_hour")
        frame = frame.loc["2020":"2022"]
        np.testing.assert_array_equal(frame.index.as_unit("ns").asi8, expected)
        records.append(frame["lag_wind"].to_numpy()[::24])
    return np.stack(records)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    checks()
    load = E124["read_json"]
    older = Path(E128["HERE"]) / "results"
    recent = Path(E127["HERE"]) / "results"
    prior_early = load(older / "summary.json")["farms"]
    prior_late = load(recent / "summary.json")["scada"]
    weather = HERE.parent / "E109-scada-wind-scale/results/paths.npz"
    specs = load(E107 / "summary.json")["farms"]
    reports = E115["read_reports"]()
    result, saved = {"farms": {}}, {}
    with (
        np.load(E108["E88_ROOT"] / "results/paths.npz", allow_pickle=False) as source,
        np.load(E107 / "status.npz", allow_pickle=False) as status,
        np.load(E116 / "paths.npz", allow_pickle=False) as others,
        np.load(weather, allow_pickle=False) as winds,
        np.load(older / "paths.npz", allow_pickle=False) as earlier_controls,
        np.load(recent / "paths.npz", allow_pickle=False) as later_controls,
    ):
        for farm, members, calendar, losses, healthy, forced, events in E128["farms"](
            specs, reports, source, status, others
        ):
            early_base = {c: v["half"]["policies"]["intersection"] for c, v in prior_early[farm]["schedules"].items()}
            if farm == "Penmanshiel_other":
                wind = additional_wind(members, calendar)
            else:
                np.testing.assert_array_equal(winds[f"{farm}_calendar"][: len(calendar)], calendar.asi8)
                wind = winds[f"{farm}_lagged_wind"][:, : len(calendar), 0, 0]
            output = {
                "early": assess(
                    farm,
                    members,
                    calendar,
                    losses,
                    healthy,
                    forced,
                    wind,
                    events,
                    "early",
                    early_base,
                    earlier_controls,
                    saved,
                    args.smoke,
                )
            }
            if farm != "Penmanshiel_other":
                calendar, losses, _, healthy, forced = E108["restore"](farm, members, source, status)
                np.testing.assert_array_equal(winds[f"{farm}_calendar"], calendar.asi8)
                later_base = {clock: cell["policies"]["intersection"] for clock, cell in prior_late[farm].items()}
                late_events = E115["event_rows"](farm, reports, "through_2022", FOLDS["late"][2])
                output["late"] = assess(
                    farm,
                    members,
                    calendar,
                    losses,
                    healthy,
                    forced,
                    winds[f"{farm}_lagged_wind"][:, :, 0, 0],
                    late_events,
                    "late",
                    later_base,
                    later_controls,
                    saved,
                    args.smoke,
                )
            result["farms"][farm] = {"members": members, "folds": output}
            print(f"{farm}: verified", flush=True)
    if not args.smoke:
        folds = result["farms"]["Penmanshiel"]["folds"]
        early, late = (folds[x]["schedules"]["three_hours"] for x in ("early", "late"))
        result["primary_pass"] = early["adds_24h"] and all(
            row["retains"] and row["observed_risk"] for row in (early, late)
        )
        out = HERE / "results"
        out.mkdir(exist_ok=True)
        (out / "summary.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf8")
        np.savez_compressed(out / "paths.npz", **saved)


if __name__ == "__main__":
    main()

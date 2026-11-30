"""Replay the E127 intersection on an earlier chronology and a different fleet."""

import argparse
import json
import platform
import runpy
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
E127 = runpy.run_path(str(HERE.parent / "E127-multiple-null-banks/replay.py"))
E124, E122, E120, E115, E113, E110, E108, E107 = (
    E127[k] for k in ("E124", "E122", "E120", "E115", "E113", "E110", "E108", "E107")
)
E114 = E124["E115"]["E114"]
E116 = HERE.parent / "E116-scada-address-transfer/results"
TEST = (2022,)


def fit(paths, role, groups, ticks, divisor):
    first, threshold, _, audit = E120["releases"](paths, role, groups, ticks, divisor)
    for row in audit:
        row["ready"] = row["first_possible_tick"] is not None
    return first, threshold, audit


def evaluate(name, members, calendar, losses, healthy, forced, events, saved, smoke):
    years = calendar.year.to_numpy()
    early = years == 2020
    late = years == 2021
    test = years == TEST[0]
    assert np.all(test | early | late) and not np.any((early | late) & test)
    assert np.all(np.diff(calendar.asi8) == pd.Timedelta(days=1).value)
    divisor = 20 * len(members)
    assert divisor in (100, 120, 180)
    result = {}
    for clock, reviews, minimum in E110["SCORES"]:
        ticks = np.asarray(reviews)
        reset = E113["paths_for"](losses, reviews, minimum)["recent"]
        paths = E122["scada_carry"](losses, reset, calendar, reviews)[..., ticks - 1]
        result[clock] = {}
        for grouping in ("half", "all"):
            groups = E110["groups"](calendar)[grouping]
            cases = {
                "year_2020": fit(paths, healthy & early, groups, ticks, divisor),
                "year_2021": fit(paths, healthy & late, groups, ticks, divisor),
                "pooled": fit(paths, healthy & (early | late), groups, ticks, divisor),
            }
            cases["intersection"] = E127["intersection"](paths, cases["year_2020"], cases["year_2021"], ticks)
            if smoke:
                continue
            assessed = {}
            for policy, (first, threshold, ranks) in cases.items():
                outcomes = E120["scada_findings"](events, first, calendar, TEST, members)
                targets = E115["summarize"](outcomes, members)
                readiness = np.broadcast_to(
                    np.array([row["ready"] for row in ranks]).reshape(len(members), -1)[:, groups], first.shape
                )
                observed_risk = E114["evaluate_risk"](
                    calendar, healthy, forced, first, np.where(readiness, 0.0, np.inf), targets, members, TEST
                )
                assessed[policy] = {
                    "events": outcomes,
                    "rank": ranks,
                    "risk": observed_risk,
                    "targets": targets,
                    "ready_cells": sum(row["ready"] for row in ranks),
                }
                key = f"{name}_{clock}_{grouping}_{policy}"
                saved[f"{key}_first"], saved[f"{key}_threshold"] = first, threshold
            candidate = assessed["intersection"]
            changes = E120["E119"]["scada_delta"](assessed["year_2021"]["events"], candidate["events"])
            retains = all(not row["target"]["lost"] for row in changes["forced"].values())
            criteria = candidate["risk"]["criteria"]
            targets_present = candidate["targets"]["forced"]["summary"]["targets"] > 0
            observed_pass = targets_present and retains and criteria["attainable_ranks"] and criteria["within_risk"]
            result[clock][grouping] = {
                "policies": assessed,
                "changes": changes,
                "retains": retains,
                "observed_pass": observed_pass,
                "full_pass": targets_present and retains and criteria["passes"],
            }
    return result


def farms(specs, reports, source, status, others):
    for name, spec in specs.items():
        members = spec["members"]
        calendar, losses, _, healthy, forced = E108["restore"](name, members, source, status)
        E108["validate_roles"](calendar, healthy, forced, spec, True)
        selected = calendar.year <= 2022
        events = E115["event_rows"](name, reports, "through_2021", TEST)
        yield name, members, calendar[selected], losses[:, selected], healthy[:, selected], forced[:, selected], events
    other = E124["read_json"](E116 / "summary.json")
    members = other["members"]
    assert not set(members) & set(specs["Penmanshiel"]["members"])
    calendar = pd.DatetimeIndex(pd.to_datetime(others["calendar"], utc=True, unit="ns")).as_unit("ns")
    events = [e for e in other["events"] if e["year"] == TEST[0]]
    yield "Penmanshiel_other", members, calendar, others["losses"], others["healthy"], others["forced"], events


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    E127["checks"]()
    E124["checks"]()
    specs = E124["read_json"](E107 / "summary.json")["farms"]
    reports = E115["read_reports"]()
    saved = {}
    result = {
        "versions": {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__},
        "farms": {},
    }
    with (
        np.load(E108["E88_ROOT"] / "results/paths.npz", allow_pickle=False) as source,
        np.load(E107 / "status.npz", allow_pickle=False) as status,
        np.load(E116 / "paths.npz", allow_pickle=False) as others,
    ):
        for name, members, *inputs in farms(specs, reports, source, status, others):
            result["farms"][name] = {
                "members": members,
                "schedules": evaluate(name, members, *inputs, saved, args.smoke),
            }
            print(f"{name}: verified", flush=True)
    if not args.smoke:
        out = HERE / "results"
        out.mkdir(exist_ok=True)
        (out / "summary.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf8")
        np.savez_compressed(out / "paths.npz", **saved)


if __name__ == "__main__":
    main()

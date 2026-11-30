"""Select address quotas from two normal-year replays, then evaluate on later roles."""

import argparse
import json
import platform
import runpy
from bisect import bisect_left
from fractions import Fraction
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "E125-rank-protected-budget"
E125 = runpy.run_path(str(PREVIOUS / "replay.py"))
E124, E120, E115, E113, E110, E108, E107, OLD = (
    E125[key] for key in ("E124", "E120", "E115", "E113", "E110", "E108", "E107", "OLD")
)
BUDGET = E125["BUDGET"]
DENOMINATOR = E125["DENOMINATOR"]
MINIMUM = E125["MINIMUM"]
TEST_YEARS = E125["TEST"]
DEVELOPMENT_YEARS = (2020, 2021)


def quota_floor(sizes, equal):
    return max(
        MINIMUM,
        *((max(1, (n + 1) * equal // DENOMINATOR) * DENOMINATOR + n) // (n + 1) for n in sizes),
    )


def choose(options, budget, equal):
    """Find the first feasible exact worst-rate bound, then minimize deviation."""
    levels = sorted({ratio for rates in options for ratio in rates.values()})

    def plan(limit):
        costs = [{q: (abs(q - equal), 0, 0, 0) for q, r in rates.items() if r <= limit} for rates in options]
        return E124["select"](costs, budget)

    index = bisect_left(levels, True, key=lambda limit: plan(limit) is not None)
    if index == len(levels):
        return [equal] * len(options), None
    return list(plan(levels[index])[1]), levels[index]


def path_scores(losses, calendar, schedule, minimum):
    reset = E113["paths_for"](losses, schedule, minimum)["recent"]
    return OLD["scada_carry"](losses, reset, calendar, schedule)[..., np.asarray(schedule) - 1]


def development_options(path, healthy, forced, years, groups, ticks, quotas, floors):
    records = []
    options = []
    for address, (score, known, floor) in enumerate(zip(path, healthy, floors, strict=True)):
        replays = [
            E124["table_of_releases"](score, known & (years == year), groups, ticks, quotas)
            for year in DEVELOPMENT_YEARS
        ]
        choices = {}
        audit = []
        for quota in quotas:
            counts = [
                E124["local_counts"](table[0][quota], known, forced, years == check_year)
                for table, check_year in zip(replays, reversed(DEVELOPMENT_YEARS), strict=True)
            ]
            ready = all(group["ready"] for table in replays for group in table[2][quota])
            ratios = [Fraction(f * DENOMINATOR, n * quota) for role in counts for f, n in role if n]
            worst = max(ratios, default=None)
            eligible = ready and quota >= floor and worst is not None
            if eligible:
                choices[quota] = worst
            audit.append(
                {
                    "address": address,
                    "quota": quota,
                    "counts": counts,
                    "early_ranks_available": ready,
                    "eligible": eligible,
                    "worst_ratio": float(worst) if worst is not None else None,
                }
            )
        options.append(choices)
        records.append(audit)
    return options, records


def evaluate_farm(farm, spec, source, flags, old, protected, protected_paths, reports, saved, smoke):
    members = spec["members"]
    calendar, losses, _, healthy, forced = E108["restore"](farm, members, source, flags)
    E108["validate_roles"](calendar, healthy, forced, spec, True)
    years = calendar.year.to_numpy()
    development = np.isin(years, DEVELOPMENT_YEARS)
    fit = years == 2022
    test = np.isin(years, TEST_YEARS)
    assert not np.any(development & fit | development & test | fit & test)
    groups = E110["groups"](calendar)["half"]
    sizes = [[int((known & fit & (groups == group)).sum()) for group in np.unique(groups)] for known in healthy]
    equal = BUDGET // len(members)
    floors = [quota_floor(rows, equal) for rows in sizes]
    quotas = tuple(range(MINIMUM, BUDGET - (len(members) - 1) * MINIMUM + 1))
    physical = E115["event_rows"](farm, reports, "through_2022", TEST_YEARS)
    out = {}
    for name, schedule, minimum in E110["SCORES"]:
        ticks = np.asarray(schedule)
        development_paths = path_scores(losses[:, development], calendar[development], schedule, minimum)
        options, audit = development_options(
            development_paths,
            healthy[:, development],
            forced[:, development],
            years[development],
            groups[development],
            ticks,
            quotas,
            floors,
        )
        vector, objective = choose(options, BUDGET, equal)
        assert sum(vector) == BUDGET
        if objective is not None:
            assert max(row[q] for row, q in zip(options, vector, strict=True)) == objective
        if smoke:
            continue
        paths = path_scores(losses, calendar, schedule, minimum)
        np.testing.assert_array_equal(paths[:, development], development_paths)
        previous = protected[name]["equal_ranks"]
        tables = [
            E124["table_of_releases"](path, known & fit, groups, ticks, quotas)
            for path, known in zip(paths, healthy, strict=True)
        ]
        first = np.stack([table[0][quota] for table, quota in zip(tables, vector, strict=True)])
        threshold = np.stack([table[1][quota] for table, quota in zip(tables, vector, strict=True)])
        expected = np.stack([table[0][quota] for table, quota in zip(tables, previous["quota"], strict=True)])
        np.testing.assert_array_equal(expected, protected_paths[f"{farm}_{name}_equal_ranks_first"])
        cell = E124["quality"](
            calendar, members, healthy, forced, physical, first, [table[2] for table in tables], vector
        )
        changes = {
            policy: E120["E119"]["scada_delta"](baseline["events"], cell["events"])
            for policy, baseline in (("equal", old[name]["policies"]["equal"]), ("E125", previous))
        }
        kept = all(not row["target"]["lost"] for row in changes["equal"]["forced"].values())
        observed_pass = (
            objective is not None and kept and cell["criteria"]["attainable"] and cell["criteria"]["observed_risk"]
        )
        witnesses = old[name]["minimum"]["joint_witnesses"]
        out[name] = cell | {
            "changes": changes,
            "observed_pass": observed_pass,
            "fallback": objective is None,
            "development_objective": float(objective) if objective is not None else None,
            "development_audit": audit,
            "floors": floors,
            "final_sizes": sizes,
            "in_e124_witnesses": any(row["quota"] == vector for row in witnesses),
        }
        saved[f"{farm}_{name}_first"] = first
        saved[f"{farm}_{name}_threshold"] = threshold
    return {"members": members, "schedules": out}


def checks():
    E124["checks"]()
    assert quota_floor([144, 171], 12) == 9
    assert quota_floor([0, 145], 12) == 1200
    assert quota_floor([300, 450], 12) == 12
    assert quota_floor([330, 459], 12) == 11
    options = [{q: Fraction((q * i) % 4, 3) for q in range(8, 13)} for i in range(1, 5)]
    trials = []
    for vector in product(*options):
        if sum(vector) == 42:
            rate = max(row[q] for row, q in zip(options, vector, strict=True))
            trials.append((rate, sum(abs(q - 10) for q in vector), vector))
    optimum, _, vector = min(trials)
    assert choose(options, 42, 10) == (list(vector), optimum)
    assert choose([{8: Fraction(0), 10: Fraction(1)}], 9, 9) == ([9], None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    checks()
    load = E124["read_json"]
    old = load(Path(E124["HERE"]) / "results/summary.json")
    protected = load(PREVIOUS / "results/summary.json")
    specs = load(E107 / "summary.json")["farms"]
    reports = E115["read_reports"]()
    result = {"versions": {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__}}
    saved = {}
    with (
        np.load(E108["E88_ROOT"] / "results/paths.npz", allow_pickle=False) as source,
        np.load(E107 / "status.npz", allow_pickle=False) as flags,
        np.load(PREVIOUS / "results/paths.npz", allow_pickle=False) as controls,
    ):
        for farm, spec in specs.items():
            result[farm] = evaluate_farm(
                farm, spec, source, flags, old[farm], protected[farm]["schedules"], controls, reports, saved, args.smoke
            )
            print(f"{farm}: verified", flush=True)
    if not args.smoke:
        out = HERE / "results"
        out.mkdir(exist_ok=True)
        (out / "summary.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf8")
        np.savez_compressed(out / "paths.npz", **saved)


if __name__ == "__main__":
    main()

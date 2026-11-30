"""Require two separately calibrated normal banks to agree on an address release."""

import argparse
import json
import platform
import runpy
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "E122-cross-period-memory"
SOURCE = HERE.parent / "E124-address-budget"
E124 = runpy.run_path(str(SOURCE / "replay.py"))
E122 = E124["OLD"]
E120, E118, E115, E113, E110, E108, E107, E101, E99 = (
    E122[k] for k in ("E120", "E118", "E115", "E113", "E110", "E108", "E107", "E101", "E99")
)
TEST = E124["TEST"]


def first_crossing(path, limit, ticks):
    hits = path > limit[..., None]
    return np.where(hits.any(axis=-1), ticks[hits.argmax(axis=-1)], 0).astype(np.uint8)


def intersection(path, left, right, ticks):
    left_first, left_limit, left_audit = left
    right_first, right_limit, right_audit = right
    limit = np.maximum(left_limit, right_limit)
    first = first_crossing(path, limit, ticks)
    expected = np.where((left_first > 0) & (right_first > 0), np.maximum(left_first, right_first), 0)
    np.testing.assert_array_equal(first, expected)
    combined = []
    for a, b in zip(left_audit, right_audit, strict=True):
        assert a["group"] == b["group"]
        combined.append({"group": a["group"], "ready": a["ready"] and b["ready"], "component_banks": [a, b]})
    return first, limit, combined


def scada_fit(paths, masks, groups, ticks, quota):
    tables = [
        E124["table_of_releases"](path, mask, groups, ticks, (quota,)) for path, mask in zip(paths, masks, strict=True)
    ]
    first = np.stack([row[0][quota] for row in tables])
    limit = np.stack([row[1][quota] for row in tables])
    return first, limit, [row[2][quota] for row in tables]


def scada_run(farm, spec, inputs, reports, saved, smoke):
    source, status, e124, e122 = inputs
    members = spec["members"]
    calendar, losses, _, healthy, forced = E108["restore"](farm, members, source, status)
    E108["validate_roles"](calendar, healthy, forced, spec, True)
    years = calendar.year.to_numpy()
    early = years == 2021
    late = years == 2022
    assert not np.any((early | late) & np.isin(years, TEST))
    groups = E110["groups"](calendar)["half"]
    quota = 60 // len(members)
    events = E115["event_rows"](farm, reports, "through_2022", TEST)
    result = {}
    for clock, reviews, minimum in E110["SCORES"]:
        ticks = np.asarray(reviews)
        reset = E113["paths_for"](losses, reviews, minimum)["recent"]
        paths = E122["scada_carry"](losses, reset, calendar, reviews)[..., ticks - 1]
        cases = {
            "year_2021": scada_fit(paths, healthy & early, groups, ticks, quota),
            "year_2022": scada_fit(paths, healthy & late, groups, ticks, quota),
            "pooled": scada_fit(paths, healthy & (early | late), groups, ticks, quota),
        }
        left_first, left_limits, left_audits = cases["year_2021"]
        right_first, right_limits, right_audits = cases["year_2022"]
        first, limits, audits = intersection(
            paths,
            (left_first, left_limits, [audit for group in left_audits for audit in group]),
            (right_first, right_limits, [audit for group in right_audits for audit in group]),
            ticks,
        )
        cases["intersection"] = (first, limits, [audits[2 * k : 2 * k + 2] for k in range(len(members))])
        for label, data, key in (
            ("year_2022", e124, f"{farm}_{clock}_equal"),
            ("pooled", e122, f"{farm}_{clock}_through_2022_carry"),
        ):
            np.testing.assert_array_equal(cases[label][0], data[f"{key}_first"])
            np.testing.assert_array_equal(cases[label][1], data[f"{key}_threshold"])
        if smoke:
            continue
        assessed = {}
        for label, (releases, threshold, audit) in cases.items():
            assessed[label] = E124["quality"](
                calendar,
                members,
                healthy,
                forced,
                events,
                releases,
                [{quota: rows} for rows in audit],
                [quota] * len(members),
            )
            saved[f"{farm}_{clock}_{label}_first"] = releases
            saved[f"{farm}_{clock}_{label}_threshold"] = threshold
        candidate = assessed["intersection"]
        changes = E120["E119"]["scada_delta"](assessed["year_2022"]["events"], candidate["events"])
        retains = all(not x["target"]["lost"] for x in changes["forced"].values())
        observed_pass = retains and candidate["criteria"]["attainable"] and candidate["criteria"]["observed_risk"]
        result[clock] = {"policies": assessed, "changes": changes, "retains": retains, "observed_pass": observed_pass}
    return result


def metro_fit(path, bank, ticks):
    groups = np.zeros(path.shape[1], dtype=int)
    roles = np.broadcast_to(np.isin(np.arange(len(groups)), bank), path.shape[:2])
    first, threshold, _, audit = E120["releases"](path, roles, groups, ticks, 40)
    for row in audit:
        row["ready"] = row["first_possible_tick"] is not None
    return first, threshold, audit


def metro_run(year, previous, base, controls, saved, smoke):
    hours, ticks, events, data, mode, bounds = E101["read_archive"](year)
    error, _ = E101["phase_error"](data, mode, ticks, bounds[0])
    prefix, carry, _, _ = E101["raw_paths"](error, mode)
    complete = np.isfinite(prefix).all(axis=(1, 2)) & np.isfinite(carry).all(axis=(1, 2))
    shape, bank, test = E101["role_masks"](hours, events, complete, bounds)
    np.testing.assert_array_equal([len(shape), len(bank), len(test)], previous["role_sizes"])
    np.testing.assert_array_equal(bank, base[f"{year}_bank"])
    np.testing.assert_array_equal(test, base[f"{year}_test"])
    split = len(bank) // 2
    left, right = bank[:split], bank[split + 1 :]
    assert hours[left[-1]] + pd.Timedelta(hours=1) <= hours[right[0]] - pd.Timedelta(minutes=10)
    assert hours[right[-1]] + pd.Timedelta(hours=1) <= hours[test[0]] - pd.Timedelta(minutes=10)
    target = E101["measured_targets"](error, ticks, events, previous["target_min"])
    plans = {"early": left, "late": right, "pooled": np.r_[left, right], "original": bank}
    result = {}
    for clock, minutes in E99["CLOCKS"].items():
        path = carry[:, minutes - 1].transpose(2, 0, 1)
        path = np.where(np.isfinite(path), path, -np.inf)
        cases = {name: metro_fit(path, rows, minutes) for name, rows in plans.items()}
        first, cutoff, audit = intersection(path, cases["early"], cases["late"], minutes)
        cases["intersection"] = (first, cutoff, audit)
        np.testing.assert_array_equal(cases["original"][0], controls[f"{year}_{clock}_carry_first"])
        np.testing.assert_array_equal(cases["original"][1], controls[f"{year}_{clock}_carry_threshold"])
        for address in range(2):
            peer = 1 - address
            shifted = path.copy()
            shifted[peer] = shifted[peer, ::-1]
            mixed = intersection(
                shifted, metro_fit(shifted, left, minutes), metro_fit(shifted, right, minutes), minutes
            )
            np.testing.assert_array_equal(mixed[0][address], first[address])
        if smoke:
            continue
        cells = {}
        for name, (first_at, threshold, ranks) in cases.items():
            cell = (
                E118["single_summary"](hours, first_at.T, events, target, test, ranks)
                if name != "intersection"
                else (
                    E118["single_summary"](
                        hours, first_at.T, events, target, test, [dict(x, held_false=None) for x in ranks]
                    )
                )
            )
            cell["rank"] = ranks
            cells[name] = cell
            saved[f"{year}_{clock}_{name}_first"] = first_at
            saved[f"{year}_{clock}_{name}_threshold"] = threshold
        candidate = cells["intersection"]
        wanted = [r["deadlines"][10] for r in candidate["events"] if r["deadlines"][10]["target"][1]]
        hits = sum(entry["delay"][1] is not None for entry in wanted)
        within = all(candidate["local_budget"]) and candidate["park_budget"]
        result[clock] = {
            "policies": cells,
            "targets": len(wanted),
            "hits": hits,
            "observed_pass": hits == len(wanted) == 2 and within,
        }
    return {"bank_counts": [len(left), len(right)], "excluded": hours[bank[split]].isoformat(), "schedules": result}


def checks():
    path = np.array([[[0.0, 2.0, 4.0], [1.0, 1.0, 2.0], [0.0, 3.0, 8.0]]])
    ticks = np.array([1, 2, 3])
    a = np.array([[1.0, 2.0, 1.0]])
    b = np.array([[2.0, 0.0, np.inf]])
    af, bf = first_crossing(path, a, ticks), first_crossing(path, b, ticks)
    ranks = [{"group": 0, "ready": True}]
    first, limit, _ = intersection(path, (af, a, ranks), (bf, b, ranks), ticks)
    assert first.tolist() == [[3, 0, 0]]
    assert limit.tolist() == [[2, 2, np.inf]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    checks()
    load = E124["read_json"]
    specs = load(E107 / "summary.json")["farms"]
    previous = load(Path(E101["HERE"]) / "results/summary.json")["years"]
    reports = E115["read_reports"]()
    result = {
        "scada": {},
        "metropt": {},
        "versions": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "pandas": pd.__version__,
        },
    }
    saved = {}
    with (
        np.load(E108["E88_ROOT"] / "results/paths.npz", allow_pickle=False) as source,
        np.load(E107 / "status.npz", allow_pickle=False) as status,
        np.load(SOURCE / "results/paths.npz", allow_pickle=False) as e124,
        np.load(BASE / "results/paths.npz", allow_pickle=False) as e122,
        np.load(E120["E119"]["E118_ROOT"] / "results/paths.npz", allow_pickle=False) as metro,
    ):
        for farm, spec in specs.items():
            result["scada"][farm] = scada_run(farm, spec, (source, status, e124, e122), reports, saved, args.smoke)
            print(f"{farm}: verified", flush=True)
        for year in (2020, 2022):
            result["metropt"][year] = metro_run(year, previous[str(year)], metro, e122, saved, args.smoke)
            print(f"MetroPT {year}: verified", flush=True)
    if not args.smoke:
        out = HERE / "results"
        out.mkdir(exist_ok=True)
        (out / "summary.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf8")
        np.savez_compressed(out / "paths.npz", **saved)


if __name__ == "__main__":
    main()

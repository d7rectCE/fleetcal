"""Evaluate context-limited carry of a fixed loss window before the budget boundary."""

import argparse
import json
import runpy
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "E122-cross-period-memory"
WIND = HERE.parent / "E109-scada-wind-scale"
E122 = runpy.run_path(str(BASE / "replay.py"))
E120, E118, E115, E114, E113, E110, E108, E107, E101, E99 = (
    E122[k] for k in ("E120", "E118", "E115", "E114", "E113", "E110", "E108", "E107", "E101", "E99")
)


def group_stable(values, allowed):
    return allowed[..., 0] & np.all(allowed & (values == values[..., :1]), axis=-1)


def scada_conditioned(carry, wind, operational):
    shape = carry.shape
    offset = np.full(shape, False)
    wind_ok = np.full(shape, False)
    groups = np.digitize(wind, (4.0, 7.0, 10.0, 13.0))
    for tick in range(1, 6):
        tail = slice(-(6 - tick), None)
        earlier = groups[:, :-1, tail]
        found = np.isfinite(wind[:, :-1, tail]) & (earlier >= 1) & (earlier <= 3)
        wind_ok[:, 1:, tick - 1] = group_stable(earlier, found)
        offset[:, 1:, tick - 1] = operational[:, :-1, tail].all(axis=-1)
    wind_ok[..., 5:] = offset[..., 5:] = True
    return {"wind": np.where(wind_ok, carry, -np.inf), "status": np.where(offset, carry, -np.inf)}


def metro_conditioned(carry, mode):
    paired = mode.reshape(-1, 360)
    available = np.full(carry.shape[:2], True)
    for minute in range(1, 10):
        tail = paired[:-1, -(60 - 6 * minute) :]
        available[0, minute - 1] = False
        # The archived code combines the compressor and valve commands as 2*COMP+DV.
        available[1:, minute - 1] = group_stable(tail // 2, (tail >= 0) & (tail <= 3))
    return np.where(available[..., None], carry, -np.inf)


def compare_fixed(paths, ticks, baseline_first, baseline_cutoff, calibrated_first, test, normal):
    exceeds = paths > baseline_cutoff[..., None]
    fixed_first = np.where(exceeds.any(axis=-1), ticks[exceeds.argmax(axis=-1)], 0)
    if np.any((fixed_first > 0) & (baseline_first == 0)):
        raise AssertionError("Removing early scores cannot create a crossing at the old threshold")
    selected = test & normal
    return {
        "lost_false_at_fixed_cutoff": ((baseline_first > 0) & (fixed_first == 0) & selected).sum(axis=1).tolist(),
        "moved_false_at_fixed_cutoff": ((baseline_first > 0) & (fixed_first > baseline_first) & selected)
        .sum(axis=1)
        .tolist(),
        "recalibration_adds_false": ((calibrated_first > 0) & (fixed_first == 0) & selected).sum(axis=1).tolist(),
    }


def status_keys(farm, clock, fold, name):
    return f"{farm}_{clock}_{fold}_{name}"


def scada_farm(farm, contract, arrays, reports, data, save, smoke):
    source, flags, winds, old = arrays
    members = contract["members"]
    calendar, values, operating, healthy, forced = E108["restore"](farm, members, source, flags)
    wind = winds[f"{farm}_lagged_wind"][..., 0]
    np.testing.assert_array_equal(winds[f"{farm}_calendar"], calendar.asi8)
    E108["validate_roles"](calendar, healthy, forced, contract, True)
    groups = E110["groups"](calendar)["half"]
    results = {}
    for clock, reviews, minimum in E110["SCORES"]:
        if smoke and clock != "closing":
            continue
        ticks = np.asarray(reviews)
        reset = E113["paths_for"](values, reviews, minimum)["recent"]
        carry = E122["scada_carry"](values, reset, calendar, reviews)
        conditioned = scada_conditioned(carry, wind, operating)
        for masked in conditioned.values():
            np.testing.assert_array_equal(carry[..., 5:], masked[..., 5:])
        results[clock] = {}
        for fold in E120["FOLDS"]:
            end, years = E115["FOLDS"][fold]
            fit = (calendar.year > 2020) & (calendar.year <= end)
            check = np.isin(calendar.year, years)
            assert not np.any(fit & check)
            events = E115["event_rows"](farm, reports, fold, years)
            previous = data["scada"][farm][clock][fold]["policies"]
            carry_key = status_keys(farm, clock, fold, "carry")
            orig_first = old[f"{carry_key}_first"]
            orig_cutoff = old[f"{carry_key}_threshold"]
            policies, diagnostic = {}, {}
            for name, path in conditioned.items():
                scheduled = path[..., ticks - 1]
                observed = np.isfinite(scheduled[..., ticks < 6]).any(axis=-1)
                first, threshold, ready, ranks = E120["releases"](
                    scheduled, healthy & fit, groups, ticks, 20 * len(members)
                )
                if clock == "closing":
                    np.testing.assert_array_equal(first, orig_first)
                    np.testing.assert_array_equal(threshold, orig_cutoff)
                found = E120["scada_findings"](events, first, calendar, years, members)
                estimates = E115["summarize"](found, members)
                risk = E114["evaluate_risk"](
                    calendar, healthy, forced, first, np.where(ready, 0.0, np.inf), estimates, members, years
                )
                change = E120["E119"]["scada_delta"](previous["carry"]["events"], found)
                early_false = E122["early_scada"](first, healthy, forced, operating, values, calendar, years)
                comparison = compare_fixed(scheduled, ticks, orig_first, orig_cutoff, first, check, healthy)
                comparison["changed_threshold_days"] = (threshold != orig_cutoff)[:, check].sum(axis=1).tolist()
                diagnostics = {
                    "early_available_normal": (observed & healthy & check).sum(axis=1).tolist(),
                    "early_available_bank": (observed & healthy & fit).sum(axis=1).tolist(),
                    "early_false": early_false,
                    "fixed": comparison,
                }
                policies[name] = {"risk": risk, "rank": ranks, "events": found, "targets": estimates}
                diagnostic[name] = diagnostics | {"change": change}
                if not smoke:
                    key = status_keys(farm, clock, fold, name)
                    save[f"{key}_first"], save[f"{key}_threshold"] = first, threshold
            found = diagnostic["wind"]["change"]["forced"]
            criteria = {
                "within": policies["wind"]["risk"]["criteria"]["within_risk"],
                "keeps": all(not found[str(limit)]["target"]["lost"] for limit in (12, 24)),
                "fewer_early": len(diagnostic["wind"]["early_false"]) < len(previous["carry"]["early_false"]),
            }
            results[clock][fold] = {"policies": policies, "diagnostic": diagnostic, "criteria": criteria}
    main = results.get("three_hours")
    passes = bool(main) and all(cell["criteria"]["within"] and cell["criteria"]["keeps"] for cell in main.values())
    fewer = bool(main) and sum(len(cell["diagnostic"]["wind"]["early_false"]) for cell in main.values()) < sum(
        len(data["scada"][farm]["three_hours"][fold]["policies"]["carry"]["early_false"]) for fold in main
    )
    return {"schedules": results, "pass": passes and fewer}


def metro_year(year, previous, paths, controls, save, smoke):
    hours, ticks, events, values, mode, bounds = E101["read_archive"](year)
    error, _ = E101["phase_error"](values, mode, ticks, bounds[0])
    prefix, carry, _, _ = E101["raw_paths"](error, mode)
    condition = metro_conditioned(carry, mode)
    np.testing.assert_array_equal(condition[:, 9:], carry[:, 9:])
    complete = np.isfinite(prefix).all(axis=(1, 2)) & np.isfinite(carry).all(axis=(1, 2))
    shape, bank, test = E101["role_masks"](hours, events, complete, bounds)
    np.testing.assert_array_equal([len(shape), len(bank), len(test)], previous["role_sizes"])
    np.testing.assert_array_equal(bank, controls[f"{year}_bank"])
    np.testing.assert_array_equal(test, controls[f"{year}_test"])
    assert hours[bank[-1]] + pd.Timedelta(hours=1) <= hours[test[0]] - pd.Timedelta(minutes=10)
    targets = E101["measured_targets"](error, ticks, events, previous["target_min"])
    ranks = np.broadcast_to(np.isin(np.arange(len(hours)), bank), (2, len(hours)))
    test_mask = np.isin(np.arange(len(hours)), test)
    groups = np.zeros(len(hours), dtype=int)
    report = {}
    for clock, minutes in E99["CLOCKS"].items():
        raw = condition[:, minutes - 1].transpose(2, 0, 1)
        path = np.where(np.isfinite(raw), raw, -np.inf)
        first, cutoff, _, audit = E120["releases"](path, ranks, groups, minutes, 40)
        key = f"{year}_{clock}_carry"
        baseline, previous_cutoff = paths[f"{key}_first"], paths[f"{key}_threshold"]
        if clock == "end":
            np.testing.assert_array_equal(first, baseline)
            np.testing.assert_array_equal(cutoff, previous_cutoff)
        for address in range(2):
            changed = path.copy()
            peer = 1 - address
            changed[peer] = changed[peer, ::-1]
            substitute, *_ = E120["releases"](changed, ranks, groups, minutes, 40)
            np.testing.assert_array_equal(first[address], substitute[address])
        cell = E118["single_summary"](hours, first.T, events, targets, test, audit)
        wanted = [row["deadlines"][10] for row in cell["events"] if row["deadlines"][10]["target"][1]]
        hits = sum(row["delay"][1] is not None for row in wanted)
        observed = np.isfinite(path[..., minutes < 10]).any(axis=-1)
        cell["early_available_normal"] = observed[:, test].sum(axis=1).tolist()
        cell["early_available_bank"] = observed[:, bank].sum(axis=1).tolist()
        cell["early_false"] = E122["early_metro"](first.T, hours, test)
        cell["fixed"] = compare_fixed(path, minutes, baseline, previous_cutoff, first, test_mask, True)
        cell["pass"] = hits == len(wanted) == 2 and all(cell["local_budget"]) and cell["park_budget"]
        report[clock] = cell
        if not smoke:
            save[f"{year}_{clock}_condition_first"] = first
            save[f"{year}_{clock}_condition_threshold"] = cutoff
    return report


def checks():
    carry = np.ones((1, 2, 24))
    status = np.ones(carry.shape, dtype=bool)
    wind = np.full(carry.shape, 8.0)
    wind[0, 0, -2] = 11
    status[0, 0, -3] = False
    a = scada_conditioned(carry, wind, status)
    assert not np.isfinite(a["wind"][0, 1, :4]).any()
    assert a["wind"][0, 1, 4] == 1
    assert not np.isfinite(a["status"][0, 1, :3]).any()
    assert a["status"][0, 1, 3] == 1
    status[0, 1] = False
    wind[0, 1] = np.nan
    for name, old in a.items():
        np.testing.assert_array_equal(old, scada_conditioned(carry, wind, status)[name])
    mode = np.ones(720, dtype=np.int8)
    mode[358] = -1
    b = metro_conditioned(np.ones((2, 60, 2)), mode)
    assert not np.isfinite(b[1, :9]).any()
    assert np.isfinite(b[1, 9:]).all()
    mode[358] = 2
    mode[360:] = -1
    np.testing.assert_array_equal(b, metro_conditioned(np.ones((2, 60, 2)), mode))
    mode[:360] = np.resize([2, 3], 360)
    assert np.isfinite(metro_conditioned(np.ones((2, 60, 2)), mode)[1]).all()


def read_json(path):
    return json.loads(path.read_text(encoding="utf8"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    checks()
    prev = read_json(BASE / "results/summary.json")
    recent = read_json(Path(E101["HERE"]) / "results/summary.json")["years"]
    specs = read_json(E107 / "summary.json")["farms"]
    reports = E115["read_reports"]()
    data, saved = {"scada": {}, "metropt": {}}, {}
    with (
        np.load(E108["E88_ROOT"] / "results/paths.npz", allow_pickle=False) as source,
        np.load(E107 / "status.npz", allow_pickle=False) as status,
        np.load(WIND / "results/paths.npz", allow_pickle=False) as winds,
        np.load(BASE / "results/paths.npz", allow_pickle=False) as old,
        np.load(E120["E119"]["E118_ROOT"] / "results/paths.npz", allow_pickle=False) as controls,
    ):
        for farm, spec in specs.items():
            data["scada"][farm] = scada_farm(farm, spec, (source, status, winds, old), reports, prev, saved, args.smoke)
            print(f"{farm}: verified", flush=True)
        for year in (2022,) if args.smoke else (2020, 2022):
            data["metropt"][year] = metro_year(year, recent[str(year)], old, controls, saved, args.smoke)
            print(f"MetroPT {year}: verified", flush=True)
    if args.smoke:
        return
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    (out / "summary.json").write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf8")
    np.savez_compressed(out / "paths.npz", **saved)


if __name__ == "__main__":
    main()

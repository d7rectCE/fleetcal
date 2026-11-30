"""Replay a fixed recent loss memory with and without reset at budget boundaries."""

import argparse
import json
import platform
import runpy
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "E120-frozen-phase-tail"
E120 = runpy.run_path(str(OLD / "replay.py"))
E118, E115, E114, E113, E110, E108, E88, E107, E101, E99 = (
    E120[k] for k in ("E118", "E115", "E114", "E113", "E110", "E108", "E88", "E107", "E101", "E99")
)
NAMES = ("prefix", "reset", "carry")


def scada_carry(loss, reset, calendar, ticks):
    steps = 24
    span = 6
    # Insert the last five positions only when adjacent calendar days belong to the same archive year.
    history = np.full((*loss.shape[:2], span - 1), np.nan)
    contiguous = (np.diff(calendar.asi8) == pd.Timedelta(days=1).value) & (calendar.year[1:] == calendar.year[:-1])
    history[:, 1:] = np.where(contiguous[None, :, None], loss[:, :-1, -(span - 1) :], np.nan)
    values = np.concatenate((history, loss), axis=-1)
    windows = np.lib.stride_tricks.sliding_window_view(values, span, axis=-1)
    count = np.isfinite(windows).sum(axis=-1)
    mean = np.where(np.isfinite(windows), windows, 0).sum(axis=-1) / np.maximum(count, 1)
    result = reset.copy()
    early = np.asarray(tuple(t for t in ticks if t < span), dtype=int) - 1
    result[..., early] = np.where(count[..., early] == span, mean[..., early], -np.inf)
    assert result.shape[-1] == steps
    return result


def require_closing_equal(ticks, releases, limits):
    if len(ticks) == 1:
        np.testing.assert_array_equal(releases["carry"], releases["reset"])
        np.testing.assert_array_equal(limits["carry"], limits["reset"])


def early_scada(first, healthy, forced, operational, errors, calendar, years):
    qualifies = np.isin(calendar.year, years)
    addresses, days = np.where(healthy & qualifies & (first > 0) & (first < 6))
    results = []
    for a, d in zip(addresses, days, strict=True):
        tick = int(first[a, d])
        assert d > 0
        before = slice(-(6 - tick), None)
        preceding = errors[a, d - 1, before]
        assert np.isfinite(preceding).all()
        results.append(
            {
                "address_index": int(a),
                "day": calendar[d].isoformat(),
                "tick": tick,
                "prior_errors": preceding.tolist(),
                "prior_operational": operational[a, d - 1, before].tolist(),
                "prior_forced_day": bool(forced[a, d - 1]),
            }
        )
    return results


def run_scada(farm, contract, source, flags, reports, store, smoke):
    members = contract["members"]
    calendar, values, operational, healthy, forced = E108["restore"](farm, members, source, flags)
    E108["validate_roles"](calendar, healthy, forced, contract, True)
    groups = E110["groups"](calendar)["half"]
    out = {}
    if smoke:
        n = 374
        values, calendar = values[:, :n], calendar[:n]
    for clock, reviews, minimum in E110["SCORES"]:
        ticks = np.asarray(reviews)
        raw = E113["paths_for"](values, reviews, minimum)
        reset = raw["recent"]
        carry = scada_carry(values, reset, calendar, reviews)
        np.testing.assert_array_equal(reset[..., 5:], carry[..., 5:])
        if smoke:
            continue
        scores = dict(zip(NAMES, (raw["prefix"], reset, carry), strict=True))
        folds = {}
        for fold in E120["FOLDS"]:
            upper, years = E115["FOLDS"][fold]
            bank = (calendar.year > 2020) & (calendar.year <= upper)
            test = np.isin(calendar.year, years)
            assert not (bank & test).any()
            events = E115["event_rows"](farm, reports, fold, years)
            cells, releases, limits = {}, {}, {}
            for name, paths in scores.items():
                first, cutoff, ready, audit = E120["releases"](
                    paths[..., ticks - 1], healthy & bank, groups, ticks, 20 * len(members)
                )
                detected = E120["scada_findings"](events, first, calendar, years, members)
                targets = E115["summarize"](detected, members)
                risk = E114["evaluate_risk"](
                    calendar, healthy, forced, first, np.where(ready, 0.0, np.inf), targets, members, years
                )
                early = (
                    early_scada(first, healthy, forced, operational, values, calendar, years) if name == "carry" else []
                )
                cells[name] = {
                    "targets": targets,
                    "events": detected,
                    "risk": risk,
                    "rank": audit,
                    "early_false": early,
                }
                releases[name], limits[name] = first, cutoff
                store[f"{farm}_{clock}_{fold}_{name}_first"] = first
                store[f"{farm}_{clock}_{fold}_{name}_threshold"] = cutoff
            require_closing_equal(ticks, releases, limits)
            change = E120["E119"]["scada_delta"](cells["reset"]["events"], cells["carry"]["events"])
            forced_change = change["forced"]
            criteria = {
                "budget": cells["carry"]["risk"]["criteria"]["within_risk"],
                "keeps_24h": not forced_change["24"]["target"]["lost"],
                "adds_12h": bool(forced_change["12"]["target"]["added"]),
            }
            folds[fold] = {"policies": cells, "changes": change, "criteria": criteria, "pass": all(criteria.values())}
        out[clock] = folds
    return out


def early_metro(first, hours, test):
    return [
        {"hour": hours[test[i]].isoformat(), "address_index": int(address), "tick": int(first[test[i], address])}
        for i, address in zip(*np.where((first[test] > 0) & (first[test] < 10)), strict=True)
    ]


def run_metro(year, previous, saved, old, store, smoke):
    hours, ticks, events, data, mode, bounds = E101["read_archive"](year)
    errors, _ = E101["phase_error"](data, mode, ticks, bounds[0])
    prefix, carry, _, _ = E101["raw_paths"](errors, mode)
    reset = carry.copy()
    reset[:, :9] = np.nan
    scores = np.stack((prefix, reset, carry), axis=-1)
    complete = np.isfinite(prefix).all(axis=(1, 2)) & np.isfinite(carry).all(axis=(1, 2))
    shape, bank, test = E101["role_masks"](hours, events, complete, bounds)
    assert shape[-1] < bank[0] and bank[-1] < test[0]
    assert hours[bank[-1]] + pd.Timedelta(hours=1) <= hours[test[0]] - pd.Timedelta(minutes=10)
    np.testing.assert_array_equal([len(shape), len(bank), len(test)], previous["role_sizes"])
    np.testing.assert_array_equal(bank, saved[f"{year}_bank"])
    np.testing.assert_array_equal(test, saved[f"{year}_test"])
    targets = E101["measured_targets"](errors, ticks, events, previous["target_min"])
    ranks = np.broadcast_to(np.isin(np.arange(len(hours)), bank), (2, len(hours)))
    groups = np.zeros(len(hours), dtype=int)
    out = {}
    for clock, minutes in E99["CLOCKS"].items():
        if smoke and clock != "end":
            continue
        cells, releases, limits = {}, {}, {}
        for i, name in enumerate(NAMES):
            path = scores[..., i][:, minutes - 1, :].transpose(2, 0, 1)
            path = np.where(np.isfinite(path), path, -np.inf)
            first, cutoff, _, audit = E120["releases"](path, ranks, groups, minutes, 40)
            prior = {"prefix": f"{year}_{clock}_prefix_release", "carry": f"{year}_{clock}_recent_release"}
            if name == "prefix":
                np.testing.assert_array_equal(first, old[f"{year}_{clock}_raw_first"])
            if name in prior:
                np.testing.assert_array_equal(first.T, saved[prior[name]])
            # Each address's independent replay ignores an altered companion.
            altered = path.copy()
            altered[1] = altered[1, ::-1]
            check, _, _, _ = E120["releases"](altered, ranks, groups, minutes, 40)
            np.testing.assert_array_equal(check[0], first[0])
            altered = path.copy()
            altered[0] = altered[0, ::-1]
            check, _, _, _ = E120["releases"](altered, ranks, groups, minutes, 40)
            np.testing.assert_array_equal(check[1], first[1])
            cells[name] = E118["single_summary"](hours, first.T, events, targets, test, audit)
            cells[name]["early_false"] = early_metro(first.T, hours, test)
            releases[name], limits[name] = first, cutoff
            if not smoke:
                store[f"{year}_{clock}_{name}_first"] = first
                store[f"{year}_{clock}_{name}_threshold"] = cutoff
        require_closing_equal(minutes, releases, limits)
        selected = [e["deadlines"][10] for e in cells["carry"]["events"] if e["deadlines"][10]["target"][1]]
        hits = sum(e["delay"][1] is not None for e in selected)
        criteria = {
            "targets": len(selected),
            "hits": hits,
            "budget": all(cells["carry"]["local_budget"]) and cells["carry"]["park_budget"],
        }
        out[clock] = {
            "policies": cells,
            "criteria": criteria,
            "pass": hits == len(selected) == 2 and criteria["budget"],
        }
    return out


def checks():
    calendar = pd.DatetimeIndex(["2021-12-31", "2022-01-01", "2022-01-02", "2022-01-04"], tz="UTC").as_unit("ns")
    periods = np.arange(96, dtype=float).reshape(1, 4, 24)
    for clock, reviews, minimum in E110["SCORES"]:
        raw = E113["paths_for"](periods, reviews, minimum)["recent"]
        carry = scada_carry(periods, raw, calendar, reviews)
        np.testing.assert_array_equal(carry[..., 5:], raw[..., 5:])
        assert not np.isfinite(carry[:, [0, 1, 3], :5]).any()
        if clock == "hourly":
            assert carry[0, 2, 0] == np.arange(43, 49).mean()
            assert carry[0, 2, 4] == np.arange(47, 53).mean()
        changed = periods.copy()
        changed[0, 2, 4:] += 200.0
        modified = scada_carry(changed, raw, calendar, reviews)
        np.testing.assert_array_equal(modified[0, 2, :4], carry[0, 2, :4])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    checks()
    data = {"metropt": {}, "scada": {}}
    arrays = {}
    previous = E120["E119"]["load_json"](Path(E101["HERE"]) / "results/summary.json", "years")
    with (
        np.load(E120["E119"]["E118_ROOT"] / "results/paths.npz", allow_pickle=False) as saved,
        np.load(OLD / "results/paths.npz", allow_pickle=False) as old,
    ):
        for year in (2022,) if args.smoke else (2020, 2022):
            data["metropt"][str(year)] = run_metro(year, previous[str(year)], saved, old, arrays, args.smoke)
            print(f"MetroPT {year}: validated", flush=True)
    specs = E120["E119"]["load_json"](E107 / "summary.json", "farms")
    with (
        np.load(E108["E88_ROOT"] / "results/paths.npz", allow_pickle=False) as source,
        np.load(E107 / "status.npz", allow_pickle=False) as flags,
    ):
        for farm, contract in specs.items():
            data["scada"][farm] = run_scada(farm, contract, source, flags, E115["read_reports"](), arrays, args.smoke)
            print(f"{farm}: validated", flush=True)
    if args.smoke:
        return
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    data["versions"] = {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__}
    (out / "summary.json").write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf8")
    np.savez_compressed(out / "paths.npz", **arrays)


if __name__ == "__main__":
    main()

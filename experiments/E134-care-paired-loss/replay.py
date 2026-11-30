"""Replay paired forecast losses on the existing CARE episodes."""

import argparse
import json
import platform
import runpy
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "E117-care-joint-path-transfer"
CARE = runpy.run_path(str(BASE / "replay.py"))
E104, E95, E96, E75, E115 = (CARE[key] for key in ("E104", "E95", "E96", "E75", "E115"))
E103 = E104["E103"]
ADDRESSES, CLOCKS, DAY, LEVEL = (CARE[key] for key in ("ADDRESSES", "CLOCKS", "DAY", "LEVEL"))
SIGNALS = ("raw", "paired_raw", "adjusted", "differential")
SCORES = ("prefix", "recent")
DEADLINES = (12, 24)


def paired_inputs(raw, facts, fit):
    persistence = np.abs(np.diff(facts, axis=0, prepend=np.full((1, facts.shape[1]), np.nan)))
    pairs = np.isfinite(raw) & np.isfinite(persistence)
    result = {"raw": raw, "paired_raw": np.where(pairs, raw, np.nan)}
    weights, supports = [], pairs[:fit].sum(axis=0).tolist()
    for address, support in enumerate(supports):
        known = pairs[:fit, address]
        baseline = persistence[:fit, address][known]
        error = raw[:fit, address][known]
        centered = baseline - baseline.mean() if len(baseline) else baseline
        variance = centered @ centered
        beta = (centered @ (error - error.mean())) / variance if support >= 24 and variance > 0 else 0.0
        weights.append(float(np.clip(beta, 0, 1)))
    result["adjusted"] = np.where(pairs, raw - np.asarray(weights) * persistence, np.nan)
    result["differential"] = np.where(pairs, raw - persistence, np.nan)
    return result, weights, supports


def signed_scores(values, ticks):
    observed = np.isfinite(values)
    count = observed.cumsum(axis=-1)
    total = np.cumsum(np.where(observed, values, 0), axis=-1)
    selected = np.asarray(ticks) - 1
    scheduled = np.isin(np.arange(values.shape[-1]), selected)
    prefix = np.where((count >= 6) & scheduled, total / np.maximum(count, 1), -np.inf)
    recent = E115["E113"]["recent_mean"](values, prefix)
    return np.stack((prefix, recent), axis=-1)[..., selected, :]


def scores_for(joined, ticks, signal):
    values = joined.transpose(2, 0, 1)
    if signal in ("raw", "paired_raw"):
        paired, _ = E115["rank_clock"](values, ticks, 6)
        return paired[:, :, np.asarray(ticks) - 1].transpose(1, 2, 0, 3)
    return signed_scores(values, ticks).transpose(1, 2, 0, 3)


def evaluate(bank, late, ticks):
    maxima = bank.max(axis=1)
    sorted_maxima = np.sort(maxima, axis=0)
    order = (len(maxima) + 1) // LEVEL
    cutoff = sorted_maxima[-order] if order else np.full(maxima.shape[1:], np.inf)
    cutoff = np.where(np.isfinite(maxima).any(axis=0), cutoff, np.inf)
    crossed = np.isfinite(late) & (late > cutoff)
    first = np.where(crossed.any(axis=1), ticks[crossed.argmax(axis=1)], 0)
    allowance = len(maxima) // LEVEL
    held = np.empty(cutoff.shape, dtype=int)
    for j, k in np.ndindex(cutoff.shape):
        values = maxima[:, j, k]
        rank = len(values) - np.searchsorted(sorted_maxima[:, j, k], values, side="left")
        held[j, k] = (np.isfinite(values) & (rank <= allowance)).sum()
    assert np.all(held <= len(maxima) // LEVEL)
    return first, cutoff, held


def collect_episode(args, archive, controls, site, cursor, smoke):
    source, meta, hourly, flags, channels, _ = args
    case = archive[0][meta.event_id]
    if not case["available"]:
        return None
    table = archive[1][meta.event_id]
    frame, split, onset, _ = hourly
    fit = source["FIT_HOURS"]
    residuals, count = source["residuals"](frame, fit)
    raw = np.abs(residuals["context"][:, :2])
    ref = E104["reference_rows"](split, fit, raw, flags)
    assert len(ref) == case["bank"] and count == case["fit_pairs"]
    assert fit <= ref.min() <= ref.max() < split
    assert np.all(np.diff(ref, axis=1) == 1) and np.all(ref[:-1, -1] < ref[1:, 0])
    assert frame.index.is_monotonic_increasing and (frame.index[1:] - frame.index[:-1] == E104["HOUR"]).all()
    facts = frame.loc[:, list(channels[:2])].to_numpy()
    inputs, weights, supports = paired_inputs(raw, facts, fit)
    if smoke:
        modified = facts.copy()
        modified[split + 3 :] += 5
        truncated, repeated, _ = paired_inputs(raw, modified, fit)
        assert repeated == weights
        for signal in SIGNALS:
            np.testing.assert_array_equal(inputs[signal][: split + 3], truncated[signal][: split + 3])
    days = table.calendar_hours.to_numpy()
    standard = table.label.eq("normal") & table.calendar_hours.eq(DAY) & table.paired_hours.ge(CARE["MINIMUM"])
    normal = standard.to_numpy()
    offsets = E104["event_offsets"](pd.DatetimeIndex(table.start), onset, days)
    records = {}
    for clock, ticks in CLOCKS.items():
        ticks = np.asarray(ticks)
        times = offsets[:, ticks - 1]
        valid = (ticks[None, :] <= days[:, None])[..., None, None]
        relevant = ((times > 0) & (times <= DAY)).any(axis=1)
        for signal, losses in inputs.items():
            late = E104["test_days"](losses, split)
            joined = np.concatenate((losses[ref], late))
            paths = scores_for(joined, ticks, signal)
            if smoke and signal == "paired_raw":
                np.testing.assert_allclose(paths, signed_scores(joined.transpose(2, 0, 1), ticks).transpose(1, 2, 0, 3))
            bank = paths[: len(ref)]
            tested = np.where(valid, paths[len(ref) :], -np.inf)
            first, cutoff, held = evaluate(bank, tested, ticks)
            for address in range(len(ADDRESSES)):
                peer = 1 - address
                changed = tested.copy()
                changed[:, :, peer] = tested[::-1, :, peer]
                changed_bank = bank.copy()
                changed_bank[:, :, peer] = bank[::-1, :, peer]
                alternate, _, _ = evaluate(changed_bank, changed, ticks)
                np.testing.assert_array_equal(first[:, address], alternate[:, address])
            for j, score in enumerate(SCORES):
                if signal == "raw":
                    expected = controls[f"{site}__raw__{clock}__{score}"][cursor : cursor + len(days)]
                    np.testing.assert_array_equal(first[..., j], expected)
                events = []
                # The observed banks have a finite score at every selected rank.
                assert not np.isneginf(cutoff[:, j]).any()
                margins = tested[..., j] - cutoff[:, j]
                for address, name in enumerate(ADDRESSES):
                    if case["targets"][address] is not True:
                        continue
                    releases = first[:, address, j]
                    elapsed = times[np.arange(len(days)), np.searchsorted(ticks, np.maximum(releases, ticks[0]))]
                    timely = (releases > 0) & (elapsed > 0) & (elapsed <= DAY)
                    events.append(
                        {
                            "episode": case["episode"],
                            "asset": case["asset"],
                            "address": name,
                            "delay": float(elapsed[timely].min()) if timely.any() else None,
                            "preempted_days": int(((releases > 0) & (elapsed <= 0) & relevant).sum()),
                            "opportunity": [
                                bool((np.isfinite(margins[..., address]) & (times > 0) & (times <= h)).any())
                                for h in DEADLINES
                            ],
                        }
                    )
                records[clock, signal, score] = {
                    "normal": first[normal, :, j] > 0,
                    "assets": table.asset.to_numpy()[normal],
                    "normal_scores": margins[normal],
                    "events": events,
                    "windows": (case["episode"], margins[relevant], times[relevant]),
                    "held": held[:, j],
                    "empty": int((~np.isfinite(bank[..., j]).any(axis=1)).sum()),
                }
    return records, {
        "episode": case["episode"],
        "label": case["label"],
        "days": len(days),
        "beta": weights,
        "pairs": supports,
        "bank": len(ref),
    }


def summarize(rows, clock):
    normal = np.concatenate([row["normal"] for row in rows])
    scores = np.concatenate([row["normal_scores"] for row in rows])
    assets = np.concatenate([row["assets"] for row in rows])
    clusters = pd.DataFrame(normal, columns=ADDRESSES).assign(asset=assets).groupby("asset")
    counts = normal.sum(axis=0)
    summary = {
        "normal_days": len(normal),
        "normal_assets": clusters.ngroups,
        "false": counts.tolist(),
        "local_intervals": [E75["clustered_interval"](clusters[a].sum(), clusters.size()) for a in ADDRESSES],
        "park_intervals": E75["clustered_interval"](clusters[list(ADDRESSES)].sum().sum(axis=1), clusters.size()),
        "within": bool((LEVEL * counts <= len(normal)).all() and 20 * counts.sum() <= len(normal)),
        "held": np.stack([row["held"] for row in rows]).sum(axis=0).tolist(),
        "empty_bank_paths": sum(row["empty"] for row in rows),
        "normal_coverage": np.isfinite(scores).any(axis=1).sum(axis=0).tolist(),
        "addresses": {},
    }
    for j, address in enumerate(ADDRESSES):
        events = [event for row in rows for event in row["events"] if event["address"] == address]
        record = {
            "targets": len(events),
            "assets": len({event["asset"] for event in events}),
            "events": events,
            "hits": [
                sum(event["delay"] is not None and event["delay"] <= deadline for event in events)
                for deadline in DEADLINES
            ],
        }
        if clock == "hourly":
            windows = [row["windows"] for row in rows if any(e["address"] == address for e in row["events"])]
            group = {
                "healthy": scores[..., j],
                "events": [(epi, margins[..., j], times) for epi, margins, times in windows],
            }
            record["frontier"] = {
                str(deadline): E103["frontier"]([group], np.arange(DAY), deadline)["sites"][0] for deadline in DEADLINES
            }
            record["individual"] = E103["individual_minima"](group, DAY)
        summary["addresses"][address] = record
    return summary


def run_site(site, controls, smoke):
    output, roles = {}, []
    position = 0
    archive = E96["archive"](site, "raw")
    for args in E95["site_inputs"](site):
        replayed = collect_episode(args, archive, controls, site, position, smoke)
        if replayed is None:
            continue
        records, metadata = replayed
        roles.append(metadata)
        position += metadata["days"]
        for key, data in records.items():
            output.setdefault(key, []).append(data)
        if smoke and len(roles) == 3:
            return {}
    assert position == len(controls[f"{site}__raw__hourly__prefix"])
    cells = {}
    for (clock, signal, score), rows in output.items():
        cells.setdefault(clock, {}).setdefault(score, {})[signal] = summarize(rows, clock)
    for tests_by_score in cells.values():
        for rules in tests_by_score.values():
            for data in rules.values():
                for address, outcomes in data["addresses"].items():
                    timely = {event["episode"] for event in outcomes["events"] if event["delay"] is not None}
                    prior = rules["raw"]["addresses"][address]["events"]
                    outcomes["lost_24"] = sorted(
                        event["episode"]
                        for event in prior
                        if event["delay"] is not None and event["episode"] not in timely
                    )
    primary = cells["hourly"]["prefix"]["adjusted"]
    outcomes = primary["addresses"].values()
    screen = primary["within"] and all(
        result["targets"] and 5 * result["hits"][-1] >= 3 * result["targets"] and not result["lost_24"]
        for result in outcomes
    )
    enough = (
        sum(row["label"] == "normal" for row in roles) >= 20
        and primary["normal_days"] >= 200
        and primary["normal_assets"] >= 12
        and all(result["targets"] >= 10 and result["assets"] >= 8 for result in outcomes)
    )
    return {"roles": roles, "cells": cells, "screen": screen, "enough": enough, "field_pass": screen and enough}


def check_small():
    base = np.tile([[0], [2], [3]], (10, 2)).astype(float)
    facts = np.r_[np.zeros((1, 2)), base.cumsum(axis=0)]
    raw = np.r_[np.full((1, 2), np.nan), base * 0.5 + 1]
    paired, beta, support = paired_inputs(raw, facts, len(facts))
    assert beta == [0.5, 0.5] and support == [30, 30]
    np.testing.assert_allclose(paired["adjusted"][1:], 1)
    signed = signed_scores(np.full((1, 1, DAY), -2.0), np.array([6, 12]))
    np.testing.assert_array_equal(signed, -2.0)
    E103["check_small"]()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    check_small()
    sites = {}
    with np.load(BASE / "results/first.npz", allow_pickle=False) as controls:
        for site in CARE["SITES"]:
            sites[site] = run_site(site, controls, args.smoke)
            print(f"CARE {site}: verified", flush=True)
    if not args.smoke:
        out = HERE / "results"
        out.mkdir(exist_ok=True)
        versions = {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__}
        payload = {"versions": versions, "sites": sites}
        (out / "summary.json").write_text(json.dumps(payload, indent=2, allow_nan=False) + "\n", encoding="utf8")


if __name__ == "__main__":
    main()

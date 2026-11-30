"""Freeze upper-tail shapes before calibrating complete industrial loss paths."""

import argparse
import json
import platform
import runpy
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
E119 = runpy.run_path(str(HERE.parent / "E119-phase-symmetric-rank" / "replay.py"))
E118, E115, E114, E113, E110, E108, E88, E107, E101, E99 = (
    E119[k] for k in ("E118", "E115", "E114", "E113", "E110", "E108", "E88", "E107", "E101", "E99")
)
POLICIES = ("raw", "global_pair", "phase_prefix", "phase_pair")
MINIMUM = 79
SCALE_FLOOR = 1e-12
FOLDS = ("through_2021", "through_2022")


def profile(data):
    """Fit each channel with pooled fallback when a review phase is sparse."""
    _, ticks, channels = data.shape
    center = np.zeros((ticks, channels))
    scale = np.ones_like(center)
    pool_center = np.zeros(channels)
    pool_scale = np.ones(channels)
    count = np.isfinite(data).sum(axis=0)
    separate = count >= MINIMUM
    supported = count.sum(axis=0) > 0
    for channel in range(channels):
        if not supported[channel]:
            continue
        values = data[:, :, channel]
        low, upper = np.quantile(values[np.isfinite(values)], (0.90, 0.95), method="linear")
        pooled_width = upper - low
        pool_center[channel] = low
        pool_scale[channel] = max(pooled_width, SCALE_FLOOR)
        center[:, channel] = low
        scale[:, channel] = pool_scale[channel]
        for review in np.flatnonzero(separate[:, channel]):
            sample = values[:, review]
            lower, higher = np.quantile(sample[np.isfinite(sample)], (0.90, 0.95), method="linear")
            center[review, channel] = lower
            scale[review, channel] = max(higher - lower, pooled_width / 4, SCALE_FLOOR)
    return {
        "center": center,
        "scale": scale,
        "pooled_center": pool_center,
        "pooled_scale": pool_scale,
        "counts": count,
        "separate": separate,
        "supported": supported,
    }


def phase_paths(raw, fit):
    all_variants = {name: [] for name in POLICIES}
    shapes = []
    for path, eligible in zip(raw, fit, strict=True):
        shape = profile(path[eligible])
        supported = shape["supported"]
        normalized = np.where(supported, (path - shape["center"]) / shape["scale"], -np.inf)
        overall = np.where(supported, (path - shape["pooled_center"]) / shape["pooled_scale"], -np.inf)
        all_variants["raw"].append(path[:, :, 0])
        all_variants["global_pair"].append(overall.max(axis=-1))
        all_variants["phase_prefix"].append(normalized[:, :, 0])
        all_variants["phase_pair"].append(normalized.max(axis=-1))
        shapes.append({k: v.tolist() for k, v in shape.items()})
    return {k: np.asarray(v) for k, v in all_variants.items()}, shapes


def releases(scores, bank, groups, ticks, divisor):
    threshold = np.full(scores.shape[:2], np.inf)
    ready = np.zeros_like(threshold, dtype=bool)
    rank_audit = []
    for j, (path, reference) in enumerate(zip(scores, bank, strict=True)):
        for key in np.unique(groups):
            selected = groups == key
            maximum = path[reference & selected].max(axis=1)
            ordered = np.sort(maximum)
            n = len(maximum)
            ranks = (n + 1) // divisor
            rank_available = ranks > 0 and np.isfinite(maximum).any()
            cutoff = ordered[-ranks] if rank_available else np.inf
            threshold[j, selected] = cutoff
            ready[j, selected] = rank_available
            held = E115["descending"](ordered, maximum)
            used = int((held <= n // divisor).sum())
            assert used <= n // divisor
            # This diagnostic assumes no declared upper bound on the score.
            possible = np.isfinite(path[selected]).any(axis=0)
            first_possible = ticks[np.flatnonzero(possible)[0]] if rank_available and possible.any() else None
            rank_audit.append(
                {
                    "address": j,
                    "group": int(key),
                    "n": n,
                    "places": ranks,
                    "held_false": used,
                    "first_possible_tick": int(first_possible) if first_possible is not None else None,
                }
            )
    crossed = scores > threshold[..., None]
    first = np.where(crossed.any(axis=-1), ticks[crossed.argmax(axis=-1)], 0).astype(np.uint8)
    np.testing.assert_array_equal(first > 0, scores.max(axis=-1) > threshold)
    return first, threshold, ready, rank_audit


def metro_run(year, previous, saved, smoke):
    hours, ticks, events, data, mode, bounds = E101["read_archive"](year)
    errors, _ = E101["phase_error"](data, mode, ticks, bounds[0])
    prefix, recent, _, _ = E101["raw_paths"](errors, mode)
    raw = np.stack((prefix, recent), axis=-1).transpose(2, 0, 1, 3)
    raw = np.where(np.isfinite(raw), raw, -np.inf)
    shape, bank, test = E101["role_masks"](hours, events, np.isfinite(raw).all(axis=(0, 2, 3)), bounds)
    assert shape[-1] < bank[0] and bank[-1] < test[0]
    assert [len(shape), len(bank), len(test)] == previous["role_sizes"]
    fitted = np.broadcast_to(np.isin(np.arange(len(hours)), shape), raw.shape[:2])
    ranked = np.broadcast_to(np.isin(np.arange(len(hours)), bank), raw.shape[:2])
    groups = np.zeros(len(hours), dtype=int)
    targets = E101["measured_targets"](errors, ticks, events, previous["target_min"])
    out, arrays = {}, {}
    for clock, minutes in E99["CLOCKS"].items():
        if smoke and clock != "end":
            continue
        scores, shapes = phase_paths(raw[:, :, minutes - 1], fitted)
        cells = {}
        for name, path in scores.items():
            first, limits, _, audit = releases(path, ranked, groups, minutes, 40)
            if name == "raw":
                np.testing.assert_array_equal(first.T, saved[f"{year}_{clock}_prefix_release"])
            elif name == "phase_pair":
                sample = np.unique(np.r_[bank, test[:4], saved[f"{year}_event_hours"]])
                alternate = path[:, sample].copy()
                for j in range(2):
                    alternate[1 - j] = alternate[1 - j, ::-1]
                    mixed, _, _, _ = releases(alternate, ranked[:, sample], groups[sample], minutes, 40)
                    np.testing.assert_array_equal(mixed[j], first[j, sample])
                    alternate[1 - j] = path[1 - j, sample]
            cells[name] = E118["single_summary"](hours, first.T, events, targets, test, audit)
            cells[name]["rank"] = audit
            arrays[f"{clock}_{name}_first"] = first
            arrays[f"{clock}_{name}_cutoff"] = limits
            arrays[f"{clock}_{name}_bank_maxima"] = path[:, bank].max(axis=-1)
        out[clock] = {"shapes": shapes, "policies": cells}
    return {"role_sizes": [len(shape), len(bank), len(test)], "schedules": out}, arrays


def scada_findings(events, release, calendar, years, members):
    test = np.isin(calendar.year, years)
    times = E88["hours_to_alarms"]({"check": release[:, test]}, calendar[test])["check"]
    local = dict(zip(members, times, strict=True))
    return [
        {
            **e,
            "delay": {
                "check": E113["first_delay"](local[e["turbine"]], e)
                if not e["excluded"] and not e["outside_archive"]
                else None
            },
        }
        for e in events
    ]


def scada_run(farm, contract, source, flags, reports, smoke):
    members = contract["members"]
    calendar, values, _, healthy, forced = E108["restore"](farm, members, source, flags)
    E108["validate_roles"](calendar, healthy, forced, contract, True)
    groups = E110["groups"](calendar)["half"]
    fitting = calendar.year == 2020
    fitted = healthy & fitting
    out, arrays = {}, {}
    for clock, reviews, minimum in E110["SCORES"]:
        if smoke and clock != "closing":
            continue
        ticks = np.asarray(reviews)
        pair, _ = E115["rank_clock"](values, reviews, minimum)
        scores, shapes = phase_paths(pair[:, :, ticks - 1], fitted)
        folds = {}
        for fold in FOLDS:
            end, years = E115["FOLDS"][fold]
            calibration = (calendar.year > 2020) & (calendar.year <= end)
            check = np.isin(calendar.year, years)
            assert not (calibration & (fitting | check)).any()
            rows = E115["event_rows"](farm, reports, fold, years)
            policies = {}
            for name, path in scores.items():
                first, cutoff, ready, audit = releases(path, healthy & calibration, groups, ticks, 20 * len(members))
                detected = scada_findings(rows, first, calendar, years, members)
                targets = E115["summarize"](detected, members)
                risk = E114["evaluate_risk"](
                    calendar, healthy, forced, first, np.where(ready, 0.0, np.inf), targets, members, years
                )
                policies[name] = {"targets": targets, "events": detected, "risk": risk, "rank": audit}
                arrays[f"{clock}_{fold}_{name}_first"] = first
                arrays[f"{clock}_{fold}_{name}_cutoff"] = cutoff
                arrays[f"{clock}_{fold}_{name}_bank_maxima"] = np.where(
                    healthy & calibration, path.max(axis=-1), -np.inf
                )
            changes = E119["scada_delta"](policies["global_pair"]["events"], policies["phase_pair"]["events"])
            forced_changes = [r["target"] for r in changes["forced"].values()]
            criteria = {
                "risk": policies["phase_pair"]["risk"]["criteria"]["within_risk"],
                "retains": all(not r["lost"] for r in forced_changes),
                "adds": any(r["added"] for r in forced_changes),
            }
            folds[fold] = {"policies": policies, "changes": changes, "phase_pair_pass": all(criteria.values())}
        out[clock] = {"shapes": shapes, "folds": folds}
    return out, arrays


def checks():
    sample = np.arange(100.0)
    data = np.stack((sample, 1.1 * sample, 0.1 * sample), axis=1)[..., None]
    data[:35, 2, 0] = -np.inf
    shape = profile(data)
    assert shape["separate"].ravel().tolist() == [True, True, False]
    np.testing.assert_allclose(shape["center"][:2, 0], [89.1, 98.01])
    assert shape["center"][2, 0] == shape["pooled_center"][0]
    arrays, old = phase_paths(data[None], np.ones((1, 100), dtype=bool))
    np.testing.assert_allclose(arrays["phase_prefix"][0, :, 0], arrays["phase_prefix"][0, :, 1])
    fit = np.arange(100) < 80
    a, model = phase_paths(data[None], fit[None])
    changed = data.copy()
    changed[80:, ...] *= 100
    b, again = phase_paths(changed[None], fit[None])
    assert again == model and old != model
    for key in POLICIES:
        np.testing.assert_equal(a[key][:, :80], b[key][:, :80])
    path = np.repeat(np.arange(100, dtype=float)[None, :, None], 3, axis=2)
    first, threshold, _, _ = releases(path, fit[None], np.zeros(100), np.arange(1, 4), 40)
    assert threshold[0, -1] == 78 and first[0, 78] == 0 and first[0, 79] == 1
    missing = np.repeat(data[None], 2, axis=3)
    missing[:, :80, :, 0] = -np.inf
    recovered, shapes = phase_paths(missing, fit[None])
    assert shapes[0]["supported"] == [False, True]
    assert np.isneginf(recovered["phase_prefix"]).all()
    np.testing.assert_equal(recovered["phase_pair"], a["phase_pair"])
    empty = recovered["phase_prefix"].copy()
    empty[:, -1, -1] = 1000
    first, threshold, ready, _ = releases(empty, fit[None], np.zeros(100), np.arange(1, 4), 40)
    assert not ready.any() and not first.any() and np.isposinf(threshold).all()


def chart(data, output):
    _, axes = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
    names = ("Сырой MAE", "Общая шкала", "Один по тактам", "Два по тактам")
    metro = data["metropt"]["2022"]["schedules"]["minute"]["policies"]
    scada = data["scada"]["Penmanshiel"]["three_hours"]["folds"]["through_2022"]["policies"]
    for ax, source, callback, title, maximum in (
        (
            axes[0],
            metro,
            lambda p: sum(
                e["deadlines"][10]["target"][1] and e["deadlines"][10]["delay"][1] is not None for e in p["events"]
            ),
            "MetroPT 2022, к 10 мин",
            2,
        ),
        (
            axes[1],
            scada,
            lambda p: p["targets"]["forced"]["summary"]["policies"]["check"]["primary"]["24"]["hits"],
            "Penmanshiel 2023–2024, к 24 ч",
            12,
        ),
    ):
        bars = ax.bar(np.arange(4), [callback(source[k]) for k in POLICIES], width=0.65)
        ax.bar_label(bars, fontsize=9, padding=2)
        ax.set_title(title)
        ax.set_xticks(np.arange(len(names)), names, rotation=16)
        ax.set_ylim(0, maximum + 1)
    axes[0].set_yticks([0, 1, 2])
    axes[0].set_ylabel("Своевременные обнаружения")
    plt.savefig(output, dpi=160)
    plt.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    checks()
    data = {"metropt": {}, "scada": {}}
    arrays = {}
    old = E119["load_json"](Path(E101["HERE"]) / "results/summary.json", "years")
    with np.load(E119["E118_ROOT"] / "results/paths.npz", allow_pickle=False) as saved:
        for year in (2020, 2022):
            data["metropt"][str(year)], artifacts = metro_run(year, old[str(year)], saved, args.smoke)
            arrays.update({f"{year}_{k}": v for k, v in artifacts.items()})
            print(f"MetroPT {year}: separate profile and rank ready", flush=True)
    specs = E119["load_json"](E107 / "summary.json", "farms")
    reports = E115["read_reports"]()
    with (
        np.load(E108["E88_ROOT"] / "results/paths.npz", allow_pickle=False) as source,
        np.load(E107 / "status.npz", allow_pickle=False) as flags,
    ):
        for farm, contract in specs.items():
            data["scada"][farm], artifacts = scada_run(farm, contract, source, flags, reports, args.smoke)
            arrays.update({f"{farm}_{k}": v for k, v in artifacts.items()})
            print(f"{farm}: separate profile and rank ready", flush=True)
    if args.smoke:
        return
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    data["versions"] = {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__}
    (out / "summary.json").write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf8")
    np.savez_compressed(out / "paths.npz", **arrays)
    chart(data, out / "comparison.png")


if __name__ == "__main__":
    main()

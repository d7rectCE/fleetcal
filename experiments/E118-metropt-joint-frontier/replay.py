"""Transfer the joint rank to hourly MetroPT loss paths and bound monotone decisions."""

import argparse
import itertools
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
E101_ROOT = HERE.parent / "E101-metropt-profile-transfer"
E101 = runpy.run_path(str(E101_ROOT / "replay.py"))
E115 = runpy.run_path(str(HERE.parent / "E115-scada-joint-rank" / "replay.py"))
E99 = E101["E99"]
DEADLINES = E101["DEADLINES"]
CLOCKS = E99["CLOCKS"]
METHODS = ("prefix", "recent", "split", "joint")
HOUR = E101["HOUR"]
DIVISOR = 40
ABSENT = -1.0


def upper_cone(scores, ready, hour, tick, common):
    """First crossing caused by one witness from an observed target path."""
    includes = (scores >= scores[hour, tick]).all(axis=-1) & ready
    if not common:
        includes[:, :tick] = False
        includes[:, tick + 1 :] = False
    return np.where(includes.any(axis=1), includes.argmax(axis=1), scores.shape[1])


def frontier(scores, ready, normal, windows, *, common):
    """Give exact in-archive false counts for upward-closed release regions."""
    assert np.isfinite(scores).all()
    size, width, _ = scores.shape
    positions = [np.argwhere(w & ready) for w in windows]
    empty = np.full(size, width)
    release_by_witness = {
        tuple(witness): upper_cone(scores, ready, *witness, common) for choices in positions for witness in choices
    }
    release_by_witness[None] = empty
    minimum = [None] * (len(windows) + 1)
    keep = None
    found = None
    allowed = len(normal) // DIVISOR
    count = 0
    for witnesses in itertools.product(*[[None, *map(tuple, w)] for w in positions]):
        first = np.minimum.reduce([empty, *[release_by_witness[x] for x in witnesses]])
        false = int((first[normal] < width).sum())
        rows = np.flatnonzero(first < width)
        hits = [bool(w[rows, first[rows]].any()) for w in windows]
        total = sum(hits)
        for j in range(total + 1):
            minimum[j] = false if minimum[j] is None else min(minimum[j], false)
        count += 1
        if false <= allowed and (keep is None or (total, -false) > keep):
            keep, found = (total, -false), (hits, witnesses)
    hits, witnesses = found
    return {
        "assignments": count,
        "observed_ticks": [len(w) for w in positions],
        "min_false_for_hits": minimum,
        "allowed": allowed,
        "best_false": -keep[1],
        "best_hits": hits,
        "best_target_witnesses": [
            {"hour_index": int(x[0]), "tick_index": int(x[1]), "coordinates": scores[x].tolist()}
            for x in witnesses
            if x is not None
        ],
    }


def windows(hours, minutes, events, duration):
    ticks = hours.to_numpy(dtype="datetime64[ns]")[:, None] + minutes * np.timedelta64(1, "m")
    result = []
    for start, stop in events:
        end = min(stop, start + pd.Timedelta(minutes=duration))
        result.append((ticks > start.to_datetime64()) & (ticks <= end.to_datetime64()))
    return result


def diagnose(hours, minutes, paths, peaks, events, targets, test):
    chosen = np.asarray(paths)[:, :, minutes - 1]
    valid = np.isfinite(chosen).any(axis=-1)
    outputs = {}
    for address in range(2):
        diagnostics = {}
        for deadline in DEADLINES:
            labels = [i for i, event in enumerate(targets) if event[deadline]["target"][address]]
            window = windows(hours, minutes, [events[i] for i in labels], deadline)
            variants = {
                "current": np.where(np.isfinite(chosen[address]), chosen[address], ABSENT),
                "maxima": peaks[address][:, minutes - 1],
            }
            result = {
                tag: {
                    policy: frontier(data, valid[address], test, window, common=common)
                    for policy, common in (("by_minute", False), ("common", True))
                }
                for tag, data in variants.items()
            }
            for tag, entry in result.items():
                a, b = entry["by_minute"]["min_false_for_hits"], entry["common"]["min_false_for_hits"]
                assert all(y is None or (x is not None and x <= y) for x, y in zip(a, b, strict=True)), tag
            diagnostics[str(deadline)] = {"targets": labels, "frontier": result}
        outputs[str(address)] = diagnostics
    return outputs


def mixed_check(paths, minutes, bank, hours_with_events, release):
    sample = np.r_[bank, hours_with_events]
    order = np.arange(len(bank))
    healthy = np.ones((2, len(sample)), dtype=bool)
    fit = np.arange(len(sample)) < len(bank)
    group = np.zeros(len(sample), dtype=int)
    for address in range(2):
        alternate = paths[:, sample].copy()
        neighbor = 1 - address
        alternate[neighbor, : len(bank)] = alternate[neighbor, order[::-1]]
        alternate[neighbor, len(bank) :] = alternate[neighbor, len(bank) :][::-1]
        peaks = np.maximum(np.maximum.accumulate(alternate, axis=2), ABSENT)
        mixed, _, _ = E115["make_decisions"](alternate, peaks, healthy, fit, group, minutes, DIVISOR)
        for name in release:
            np.testing.assert_array_equal(mixed[name][address, len(bank) :], release[name][address, hours_with_events])


def single_summary(hours, releases, events, targets, test, held):
    false = (releases[test] > 0).sum(axis=0)
    return {
        "false": false.tolist(),
        "local_budget": (DIVISOR * false <= len(test)).tolist(),
        "park_budget": bool(20 * false.sum() <= len(test)),
        "intervals": E99["intervals"](hours[test], releases[test]),
        "held_veto": [x["held_false"] for x in held],
        "events": E101["events_with_releases"](hours, releases, events, targets),
    }


def run(year, previous, store, smoke):
    hours, ticks, physical, values, mode, bounds = E101["read_archive"](year)
    losses, fits = E101["phase_error"](values, mode, ticks, bounds[0])
    if year == 2022:
        old_errors, _, _ = E99["errors"](values, mode, ticks)
        np.testing.assert_array_equal(losses, old_errors[:, 1])
    prefix, recent, _, _ = E101["raw_paths"](losses, mode)
    complete = np.isfinite(prefix).all(axis=(1, 2)) & np.isfinite(recent).all(axis=(1, 2))
    dev, bank, test = E101["role_masks"](hours, physical, complete, bounds)
    assert [len(dev), len(bank), len(test)] == previous["role_sizes"]
    for key, rows in (("profile", dev), ("bank", bank), ("test", test)):
        np.testing.assert_array_equal(rows, store[f"{year}_{key}"])
    baseline = np.median(prefix[bank][:, np.asarray(DEADLINES) - 1], axis=0)
    target_threshold = np.maximum(1.5 * baseline, baseline + E101["E71"]["DELTA"])
    np.testing.assert_array_equal(target_threshold, previous["target_min"])
    targets = E101["measured_targets"](losses, ticks, physical, target_threshold)
    assert hours[bank[-1]] < hours[test[0]] and len(bank) >= 79
    all_paths = np.stack((prefix, recent), axis=-1).transpose(2, 0, 1, 3)
    all_paths = np.where(np.isfinite(all_paths), all_paths, -np.inf)
    fit = np.isin(np.arange(len(hours)), bank)
    mask = np.broadcast_to(fit, all_paths.shape[:2])
    selected_events = np.unique(
        np.flatnonzero(np.logical_or.reduce([w.any(axis=1) for w in windows(hours, CLOCKS["minute"], physical, 30)]))
    )
    out, arrays = (
        {},
        {
            "hours": hours.to_numpy(dtype="datetime64[s]"),
            "bank": bank,
            "test": test,
            "event_hours": selected_events,
        },
    )
    for clock, minutes in CLOCKS.items():
        live = np.full_like(all_paths, -np.inf)
        live[:, :, minutes - 1] = all_paths[:, :, minutes - 1]
        peaks = np.maximum(np.maximum.accumulate(live, axis=2), ABSENT)
        if smoke:
            keep = np.unique(np.r_[bank, selected_events, test[:3]])
            release, _, _ = E115["make_decisions"](
                live[:, keep],
                peaks[:, keep],
                mask[:, keep],
                fit[keep],
                np.zeros(len(keep), dtype=int),
                minutes,
                DIVISOR,
            )
            np.testing.assert_array_equal(release["prefix"].T, store[f"{year}_{clock}_prefix_release"][keep])
            continue
        release, ready, held = E115["make_decisions"](
            live, peaks, mask, fit, np.zeros(len(fit), dtype=int), minutes, DIVISOR
        )
        assert all(r.all() for r in ready.values())
        np.testing.assert_array_equal(release["prefix"].T, store[f"{year}_{clock}_prefix_release"])
        if clock != "end":
            np.testing.assert_array_equal(release["recent"].T, store[f"{year}_{clock}_rolling_release"])
        mixed_check(live, minutes, bank, selected_events, release)
        results = {name: single_summary(hours, f.T, physical, targets, test, held) for name, f in release.items()}
        out[clock] = {
            "policies": results,
            "held": held,
            "frontier": diagnose(hours, minutes, live, peaks, physical, targets, test),
        }
        for name, f in release.items():
            arrays[f"{clock}_{name}_release"] = f.T
        arrays[f"{clock}_bank_maxima"] = peaks[:, bank, -1].transpose(1, 0, 2)
        event_rank = event_ranks(peaks, bank, selected_events, minutes, live, release["joint"])
        arrays[f"{clock}_joint_event_rank"] = event_rank
    return {
        "role_sizes": [len(dev), len(bank), len(test)],
        "forecast_cells": fits,
        "target_min": target_threshold.tolist(),
        "schedules": out,
    }, arrays


def event_ranks(peaks, bank, event_hours, minutes, paths, releases):
    ticks = minutes - 1
    rows = []
    for history, path, first in zip(peaks, paths, releases, strict=True):
        test = history[event_hours][:, ticks]
        _, row = E115["rank_pair"](history[bank, -1], test.reshape(-1, 2))
        ranks = row.reshape(len(event_hours), len(ticks))
        usable = np.isfinite(path[event_hours][:, ticks]).any(axis=-1)
        crossed = usable & (ranks <= (len(bank) + 1) // DIVISOR)
        np.testing.assert_array_equal(
            np.where(crossed.any(axis=1), minutes[crossed.argmax(axis=1)], 0), first[event_hours]
        )
        rows.append(ranks)
    return np.stack(rows, axis=-1)


def check_small():
    E115["check_small"]()
    x = np.array([[[0, 0], [3, 1]], [[0, 0], [1, 3]], [[0, 0], [4, 2]], [[0, 0], [2, 4]]], dtype=float)
    targets = [np.eye(4, 2, k=1, dtype=bool), np.array([[0, 0], [0, 1], [0, 0], [0, 0]], dtype=bool)]
    ready = np.ones(x.shape[:2], dtype=bool)
    for common in (False, True):
        result = frontier(x, ready, np.array([2, 3]), targets, common=common)
        assert result["min_false_for_hits"] == [0, 1, 2]
    hours = pd.date_range("2022-01-01", periods=2, freq="h")
    start, end = pd.Timestamp("2022-01-01 00:55"), pd.Timestamp("2022-01-01 01:02")
    [boundary] = windows(hours, np.array([2, 55, 60]), [(start, end)], 10)
    np.testing.assert_array_equal(boundary, [[False, False, True], [True, False, False]])


def chart(data, path):
    example = data["2022"]["schedules"]
    _, ax = plt.subplots(figsize=(9, 4.1), layout="constrained")
    series = [
        ("current", "common", "Текущие, общая граница"),
        ("maxima", "common", "Максимумы, общая граница"),
        ("current", "by_minute", "Текущие, по минутам"),
        ("maxima", "by_minute", "Максимумы, по минутам"),
    ]
    for i, (kind, mode, label) in enumerate(series):
        vals = [
            example[clock]["frontier"]["1"]["10"]["frontier"][kind][mode]["min_false_for_hits"][-1]
            for clock in ("minute", "five_minutes")
        ]
        bars = ax.bar(np.arange(2) + (i - 1.5) * 0.19, [0 if v is None else v for v in vals], 0.18, label=label)
        ax.bar_label(bars, labels=["н/д" if v is None else str(v) for v in vals], padding=3, fontsize=8)
    ax.axhline(
        example["minute"]["frontier"]["1"]["10"]["frontier"]["maxima"]["common"]["allowed"],
        color="0.4",
        linestyle="--",
        label="Локальная квота",
    )
    ax.set_xticks(np.arange(2), ("Каждую минуту", "Каждые 5 минут"))
    ax.set_ylabel("Минимум ложных тревог для 2 из 2 целей")
    ax.legend(fontsize=8)
    plt.savefig(path, dpi=160)
    plt.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    check_small()
    old = json.loads((E101_ROOT / "results/summary.json").read_text(encoding="utf8"))["years"]
    data, arrays = {}, {}
    with np.load(E101_ROOT / "results/paths.npz", allow_pickle=False) as store:
        for year in (2020, 2022):
            label = str(year)
            data[label], exposed = run(year, old[label], store, args.smoke)
            arrays.update({f"{year}_{key}": item for key, item in exposed.items()})
            print(f"MetroPT {year}: chronology and original release parity checked", flush=True)
    if args.smoke:
        return
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    versions = {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__}
    (out / "summary.json").write_text(
        json.dumps({"versions": versions, "archives": data}, indent=2, allow_nan=False) + "\n", encoding="utf8"
    )
    np.savez_compressed(out / "paths.npz", **arrays)
    chart(data, out / "frontier.png")


if __name__ == "__main__":
    main()

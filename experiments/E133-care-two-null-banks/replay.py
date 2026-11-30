"""Test two chronological normal banks on measured CARE forecast losses."""

import argparse
import json
import runpy
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "E117-care-joint-path-transfer"
CARE = runpy.run_path(str(BASE / "replay.py"))
E132 = runpy.run_path(str(HERE.parent / "E132-smoothed-reserve-rank/replay.py"))
E104, E95, E96, E75, E115 = (CARE[k] for k in ("E104", "E95", "E96", "E75", "E115"))
LABELS, CLOCKS = CARE["ADDRESSES"], CARE["CLOCKS"]
LEVEL = CARE["LEVEL"]
POLICIES = ("pooled", "early", "late", "intersection", "smoothed")


def ordinary(path, bank):
    order = (len(bank) + 1) // LEVEL
    maximum = np.sort(bank, axis=0)
    threshold = maximum[-order] if order else np.full(path.shape[-1], np.inf)
    return np.isfinite(path) & (path > threshold)


def probabilities(path, maxima):
    middle = len(maxima) // 2
    early, late = maxima[:middle], maxima[middle:]
    left, right = ordinary(path, early), ordinary(path, late)
    smooth = [
        np.stack([E132["marginals"](path[..., j], sample[:, j], LEVEL) for j in range(path.shape[-1])], axis=-1)
        for sample in (early, late)
    ]
    result = (
        ordinary(path, maxima).astype(float),
        left.astype(float),
        right.astype(float),
        (left & right).astype(float),
        np.minimum(*smooth),
    )
    return dict(zip(POLICIES, result, strict=True))


def available_banks(maxima):
    split = len(maxima) // 2
    early, late = maxima[:split], maxima[split:]
    pooled_ready = ((len(maxima) + 1) // LEVEL > 0) & np.isfinite(maxima).any(axis=0)
    early_ready = ((len(early) + 1) // LEVEL > 0) & np.isfinite(early).any(axis=0)
    late_ready = ((len(late) + 1) // LEVEL > 0) & np.isfinite(late).any(axis=0)
    smoothed_ready = np.isfinite(early).any(axis=0) & np.isfinite(late).any(axis=0)
    return dict(
        zip(POLICIES, (pooled_ready, early_ready, late_ready, early_ready & late_ready, smoothed_ready), strict=True)
    )


def event_prob(accept, offsets, limit):
    before = np.where(offsets <= 0, accept, 0.0).max(axis=1)
    after = np.where((offsets > 0) & (offsets <= limit), accept, 0.0).max(axis=1)
    return float(1 - np.prod(1 - np.maximum(after - before, 0)))


def episode(site, args, archive, controls, cursor, smoke):
    source, meta, hourly, flags, _, _ = args
    frame, split, onset, _ = hourly
    case = archive[0][meta.event_id]
    if not case["available"]:
        return [], None
    table = archive[1][meta.event_id]
    fit = source["FIT_HOURS"]
    residual, pairs = source["residuals"](frame, fit)
    losses = np.abs(residual["context"][:, :2])
    ref = E104["reference_rows"](split, fit, losses, flags)
    assert (len(ref), pairs) == (case["bank"], case["fit_pairs"])
    assert fit <= ref.min() <= ref.max() < split and np.all(ref[:-1, -1] < ref[1:, 0])
    late = E104["test_days"](losses, split)
    days = table.calendar_hours.to_numpy()
    np.testing.assert_array_equal(np.isfinite(late).all(axis=2).sum(axis=1), table.paired_hours)
    normal = (
        table.label.eq("normal") & table.calendar_hours.eq(24) & table.paired_hours.ge(CARE["MINIMUM"])
    ).to_numpy()
    offsets = E104["event_offsets"](pd.DatetimeIndex(table.start), onset, days)
    records = []
    for clock, ticks in CLOCKS.items():
        ticks = np.asarray(ticks)
        joined = np.concatenate((losses[ref], late)).transpose(2, 0, 1)
        paired, _ = E115["rank_clock"](joined, ticks, 6)
        scores = paired[:, :, ticks - 1, :].transpose(1, 2, 0, 3)
        for channel, signal in enumerate(("prefix", "recent")):
            path = scores[len(ref) :, ..., channel]
            path = np.where((ticks[None, :, None] <= days[:, None, None]), path, -np.inf)
            maxima = scores[: len(ref), ..., channel].max(axis=1)
            evaluated = probabilities(path, maxima)
            ready = available_banks(maxima)
            pooled = evaluated["pooled"] > 0
            first = np.where(pooled.any(axis=1), ticks[pooled.argmax(axis=1)], 0)
            key = f"{site}__raw__{clock}__{signal}"
            np.testing.assert_array_equal(first, controls[key][cursor : cursor + len(days)])
            for address in range(len(LABELS)):
                peer = 1 - address
                changed = path.copy()
                changed[..., peer] = path[::-1, :, peer]
                altered = maxima.copy()
                altered[:, peer] = maxima[::-1, peer]
                alternate = probabilities(changed, altered)
                for name in POLICIES:
                    np.testing.assert_array_equal(evaluated[name][..., address], alternate[name][..., address])
            for name, accept in evaluated.items():
                if smoke:
                    continue
                events = []
                for j, address in enumerate(LABELS):
                    if case["targets"][j] is not True:
                        continue
                    events.append(
                        {
                            "episode": case["episode"],
                            "asset": case["asset"],
                            "address": address,
                            "probabilities": [event_prob(accept[..., j], offsets[:, ticks - 1], h) for h in (12, 24)],
                            "opportunity": [
                                bool(
                                    ready[name][j]
                                    and np.any(
                                        (offsets[:, ticks - 1] > 0)
                                        & (offsets[:, ticks - 1] <= h)
                                        & np.isfinite(path[..., j])
                                    )
                                )
                                for h in (12, 24)
                            ],
                        }
                    )
                records.append(
                    (clock, signal, name, events, accept.max(axis=1)[normal], table.asset.to_numpy()[normal])
                )
    sizes = [len(ref) // 2, len(ref) - len(ref) // 2]
    return records, {"id": case["episode"], "label": case["label"], "bank_sizes": sizes, "days": len(days)}


def summarize(rows):
    events = [e for group, _, _ in rows for e in group]
    normal = np.concatenate([a for _, a, _ in rows])
    assets = np.concatenate([a for _, _, a in rows])
    by_asset = pd.DataFrame(normal, columns=LABELS).assign(asset=assets).groupby("asset")
    counts = normal.sum(axis=0)
    targets = [[x for x in events if x["address"] == label] for label in LABELS]
    expected = [
        np.asarray([e["probabilities"] for e in items]).reshape(-1, 2).sum(axis=0).tolist() for items in targets
    ]
    intervals = [E75["clustered_interval"](by_asset[a].sum(), by_asset.size()) for a in LABELS]
    return {
        "false": counts.tolist(),
        "normal": len(normal),
        "normal_assets": by_asset.ngroups,
        "local_intervals": intervals,
        "park_intervals": E75["clustered_interval"](by_asset[list(LABELS)].sum().sum(axis=1), by_asset.size()),
        "within": bool((40 * counts <= len(normal) + 1e-12).all() and 20 * counts.sum() <= len(normal) + 1e-12),
        "targets": list(map(len, targets)),
        "expected": expected,
        "target_assets": [len({x["asset"] for x in items}) for items in targets],
        "events": events,
    }


def run_site(site, archive, controls, smoke):
    sets, episodes = {}, []
    position = 0
    for args in E95["site_inputs"](site):
        records, audit = episode(site, args, archive, controls, position, smoke)
        if audit is None:
            continue
        episodes.append(audit)
        position += audit["days"]
        for clock, signal, name, *sample in records:
            sets.setdefault((clock, signal, name), []).append(sample)
        if smoke and len(episodes) == 3:
            return {}
    cells = {}
    for (clock, signal, name), rows in sets.items():
        cells.setdefault(clock, {}).setdefault(signal, {})[name] = summarize(rows)
    for clock in cells.values():
        for rules in clock.values():
            old = {(e["episode"], e["address"]): e["probabilities"][1] for e in rules["pooled"]["events"]}
            for name, item in rules.items():
                item["lost_24"] = [
                    [e["episode"], e["address"]]
                    for e in item["events"]
                    if e["probabilities"][1] + 1e-12 < old[e["episode"], e["address"]]
                ]
                item["fraction"] = all(
                    n > 0 and count[1] >= 0.60 * n for count, n in zip(item["expected"], item["targets"], strict=True)
                )
                item["screen"] = item["within"] and item["fraction"] and not item["lost_24"]
                enough = (
                    sum(e["label"] == "normal" for e in episodes) >= 20
                    and item["normal"] >= 200
                    and item["normal_assets"] >= 12
                    and min(item["targets"]) >= 10
                    and min(item["target_assets"]) >= 8
                )
                item["field_pass"] = item["screen"] and enough
    return {"episodes": episodes, "schedules": cells}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    E132["checks"]()
    path = np.array([[0.2, 0.4], [0.1, 0.3]])
    assert np.isclose(event_prob(path, np.array([[-1, 1], [2, 3]]), 3), 0.44)
    report = {}
    with np.load(BASE / "results/first.npz", allow_pickle=False) as controls:
        for site in CARE["SITES"]:
            report[site] = run_site(site, E96["archive"](site, "raw"), controls, args.smoke)
            print(f"CARE {site}: verified", flush=True)
    if not args.smoke:
        out = HERE / "results"
        out.mkdir(exist_ok=True)
        (out / "summary.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf8")


if __name__ == "__main__":
    main()

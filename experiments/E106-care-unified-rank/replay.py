"""Jointly rank context-scaled period maxima, including periods with missing wind."""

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
E105_ROOT = HERE.parent / "E105-care-context-rank"
E105 = runpy.run_path(str(E105_ROOT / "replay.py"))
E104, E96, E95, E75, E13 = (E105[name] for name in ("E104", "E96", "E95", "E75", "E13"))
DAY, HOUR, SITES, ADDRESSES, INPUTS, CLOCKS, DEADLINES = (
    E105[name] for name in ("DAY", "HOUR", "SITES", "ADDRESSES", "INPUTS", "CLOCKS", "DEADLINES")
)
FLOOR = 1e-12


def context_labels(wind):
    boundary = E105["balanced_split"](wind)
    if not np.isfinite(boundary):
        return np.full(len(wind), -1, dtype=int)
    return np.where(np.isfinite(wind), wind > boundary, -1)


def order_index(size):
    return (9 * size + 9) // 10 - 1


def order_excluding_one(values, k):
    """Vector of kth order statistics with each row removed in turn."""
    values = np.asarray(values)
    ordered = np.sort(values, axis=0)
    return np.where(values <= ordered[k], ordered[k + 1], ordered[k])


def full_scores(maxima, labels):
    pooled = order_excluding_one(maxima, order_index(len(maxima) - 1))
    for group in (0, 1):
        members = labels == group
        if members.any():
            pooled[members] = order_excluding_one(maxima[members], order_index(int(members.sum()) - 1))
    return maxima / np.maximum(pooled, FLOOR)


def compare_in_context(reference, label, trial, label_trial):
    """Compare all reference scores against one or many successive trial maxima."""
    # The new maximum can enter a reference role's quantile. With that role
    # excluded, insertion at a fixed order statistic clamps between two neighbors.
    peers = reference[(label == label_trial) | (label_trial == -1)]
    own = np.sort(peers, axis=0)[order_index(len(peers))]
    relative_trial = trial / np.maximum(own, FLOOR)
    n = len(reference)
    limits = np.empty((2, n, reference.shape[1]))
    for group in (-1, 0, 1):
        members = label == group
        if not members.any():
            continue
        neighbors = reference if group == -1 else reference[members]
        values = neighbors
        if len(values) <= 2:
            raise ValueError("Insufficient peers for the 90th-percentile update")
        if group == -1 or group == label_trial:
            k = order_index(len(values))
            if k == len(values) - 1:
                lo = order_excluding_one(values, k - 1)
                hi = np.full_like(lo, np.inf)
            else:
                lo = order_excluding_one(values, k - 1)
                hi = order_excluding_one(values, k)
        else:
            lo = hi = order_excluding_one(values, order_index(len(values) - 1))
        if group == -1:
            lo, hi = lo[members], hi[members]
        limits[0, members] = lo
        limits[1, members] = hi
    denom = np.clip(trial[:, None, :], limits[0], limits[1])
    relative_reference = reference[None] / np.maximum(denom, FLOOR)
    return 1 + (relative_reference >= relative_trial[:, None]).sum(axis=1)


def path_rank(reference, labels, score, clock):
    seen = np.maximum.accumulate(score, axis=0)
    ranked = compare_in_context(reference, labels[:-1], np.maximum(seen, 0), labels[-1])
    assert np.all(np.diff(ranked, axis=0) <= 0)
    crossed = np.isfinite(score) & (ranked <= (len(reference) + 1) // 40)
    release = np.where(crossed.any(axis=0), clock[crossed.argmax(axis=0)], 0)
    return release, ranked[-1]


def finite_count(maxima, labels):
    flags = E105["finite_flags"](full_scores(maxima, labels))
    assert np.all(flags.sum(axis=0) <= len(maxima) // 40)
    return flags.sum(axis=0)


def replay_variant(reference_score, score, wind_bank, wind_test, clock, table, case):
    maximum = reference_score.max(axis=1)
    assert np.isfinite(maximum).all() and (maximum >= 0).all()
    scores = np.where(clock[None, :, None] <= table.calendar_hours.to_numpy()[:, None, None], score, -np.inf)
    nominations = np.empty((len(scores), len(ADDRESSES)), dtype=int)
    ranks = np.empty_like(nominations)
    local = []
    for i, (wind, path) in enumerate(zip(wind_test, scores, strict=True)):
        labels = context_labels(np.r_[wind_bank, wind])
        nominations[i], ranks[i] = path_rank(maximum, labels, path, clock)
        for healthy in range(len(ADDRESSES)):
            mixed = path.copy()
            mixed[:, 1 - healthy] = scores[(i + 1) % len(scores), :, 1 - healthy]
            released, _ = path_rank(maximum, labels, mixed, clock)
            assert released[healthy] == nominations[i, healthy]
        local.append(labels[-1] >= 0)
    pooled = E105["release"](scores, np.broadcast_to(E105["rank_cut"](maximum), nominations.shape), clock)
    uniform = np.full(len(maximum) + 1, -1, dtype=int)
    for path, release in zip(scores, pooled, strict=True):
        ranked, _ = path_rank(maximum, uniform, path, clock)
        np.testing.assert_array_equal(ranked, release)
    np.testing.assert_array_equal(finite_count(maximum, uniform[:-1]), E105["finite_flags"](maximum).sum(axis=0))

    normal = table.label.eq("normal") & table.calendar_hours.eq(DAY) & table.paired_hours.ge(E104["MINIMUM"])
    offsets = E104["event_offsets"](
        pd.DatetimeIndex(table.start), pd.Timestamp(case["onset"]), table.calendar_hours.to_numpy()
    )
    events = []
    for j, address in enumerate(ADDRESSES):
        if case["targets"][j] is not True:
            continue
        delay = np.asarray((table.start - pd.Timestamp(case["onset"])) / HOUR) + nominations[:, j]
        hits = (nominations[:, j] > 0) & (delay > 0) & (delay <= DAY)
        windows = (offsets[:, clock - 1] > 0) & np.isfinite(scores[:, :, j])
        events.append(
            {
                "episode": case["episode"],
                "address": address,
                "delay": float(delay[hits].min()) if hits.any() else None,
                "available": {str(t): bool((windows & (offsets[:, clock - 1] <= t)).any()) for t in DEADLINES},
            }
        )
    known = np.isfinite(wind_test)
    selected = np.asarray(local, dtype=bool)
    return {
        "assets": table.asset.to_numpy()[normal],
        "false_paths": nominations[normal] > 0,
        "ready": np.ones(normal.sum(), dtype=bool),
        "wind_known": known[normal],
        "group_used": selected[normal],
        "first": nominations,
        "pooled": pooled,
        "rank": ranks,
        "events": events,
        "finite": finite_count(maximum, context_labels(wind_bank)),
        "bank_size": len(maximum),
    }


def site_records(site, smoke):
    cases, calendars = E96["archive"](site, "raw")
    records, identities = {}, []
    for i, args in enumerate(E95["site_inputs"](site)):
        source, meta, hourly, flags, channels, exogenous = args
        case = cases[meta.event_id]
        if case["available"]:
            frame, split, _, _ = hourly
            table = calendars[meta.event_id]
            fit_end = source["FIT_HOURS"]
            residuals, pairs = source["residuals"](frame, fit_end)
            raw = np.abs(residuals["context"][:, :2])
            reference = E104["reference_rows"](split, fit_end, raw, flags)
            assert (len(reference), pairs) == (case["bank"], case["fit_pairs"])
            assert table.start.tolist() == frame.index[split::DAY].tolist()
            wind = frame[exogenous[0]].to_numpy(dtype=float)
            bank_wind = E105["wind_context"](wind, reference[:, 0])
            late_wind = E105["wind_context"](wind, np.arange(split, len(wind), DAY))
            context = E13["lagged_context"](frame, channels, exogenous)[:, [0, 2]]
            scaled, _ = E95["scaled_losses"](context, raw, fit_end)
            losses = {"scaled": scaled, "raw": raw}
            for mode, method in INPUTS:
                bank = E105["score_for"](losses[mode][reference], method)
                late = E105["score_for"](E104["test_days"](losses[mode], split), method)
                for name, clock in CLOCKS.items():
                    result = replay_variant(
                        bank[:, clock - 1], late[:, clock - 1], bank_wind, late_wind, clock, table, case
                    )
                    records.setdefault((mode, method, name), []).append(result)
            identities.append(table)
        if smoke and i == 2:
            break
    return records, pd.concat(identities, ignore_index=True)


def summarize(rows):
    assets = np.concatenate([r["assets"] for r in rows])
    errors = np.concatenate([r["false_paths"] for r in rows])
    wind = np.concatenate([r["wind_known"] for r in rows])
    groups = np.concatenate([r["group_used"] for r in rows])
    frame = pd.DataFrame(errors, columns=ADDRESSES).assign(asset=assets)
    grouping = frame.groupby("asset")
    events = [event for r in rows for event in r["events"]]
    by_address = [[e for e in events if e["address"] == name] for name in ADDRESSES]
    addresses = errors.sum(axis=0).tolist()
    return {
        "days": len(frame),
        "available_days": len(frame),
        "grouped_days": int(groups.sum()),
        "local_fallback_days": int((wind & ~groups).sum()),
        "missing_wind_days": int((~wind).sum()),
        "false": addresses,
        "false_by_grouping": [errors[groups].sum(axis=0).tolist(), errors[~groups].sum(axis=0).tolist()],
        "mixed_false": addresses,
        "interval": E75["clustered_interval"](grouping[list(ADDRESSES)].sum().sum(axis=1), grouping.size()),
        "targets": [len(group) for group in by_address],
        "timely": {
            str(t): [sum(e["delay"] is not None and e["delay"] <= t for e in group) for group in by_address]
            for t in DEADLINES
        },
        "available_targets": {
            str(t): [sum(e["available"][str(t)] for e in group) for group in by_address] for t in DEADLINES
        },
        "events": events,
        "finite_count": np.sum([row["finite"] for row in rows], axis=0).tolist(),
        "finite_roles": sum(row["bank_size"] for row in rows),
        "finite_cap": sum(row["bank_size"] // 40 for row in rows),
    }


def check_small():
    rng = np.random.default_rng(78001)
    for wind in (np.r_[rng.integers(0, 9, 87), np.nan, np.nan], np.ones(42), np.full(91, np.nan)):
        n = len(wind)
        maxima = rng.integers(0, 9, size=(n, 2)).astype(float)
        labels = context_labels(wind)
        order = rng.permutation(n)
        actual = full_scores(maxima, labels)
        check = []
        for i, group in enumerate(labels):
            peers = (labels == group if group >= 0 else np.ones(n, dtype=bool)) & (np.arange(n) != i)
            bank = np.sort(maxima[peers], axis=0)
            check.append(maxima[i] / np.maximum(bank[order_index(len(bank))], FLOOR))
        np.testing.assert_array_equal(actual, check)
        np.testing.assert_array_equal(actual[order], full_scores(maxima[order], context_labels(wind[order])))
        finite = E105["finite_flags"](actual)
        for i in range(n):
            inactive = np.arange(n) != i
            trials = np.linspace(0, 12, 21)[:, None] * np.ones((1, 2))
            prefix = compare_in_context(maxima[inactive], labels[inactive], trials, labels[i])
            assert np.all(np.diff(prefix, axis=0) <= 0)
            closed = compare_in_context(maxima[inactive], labels[inactive], maxima[i : i + 1], labels[i])
            np.testing.assert_array_equal(closed[0] <= n // 40, finite[i])
            for trial, expected in zip(trials, prefix, strict=True):
                augmented = maxima.copy()
                augmented[i] = trial
                recomputed = full_scores(augmented, labels)
                np.testing.assert_array_equal(expected, (recomputed >= recomputed[i]).sum(axis=0))


def chart(sites, prior, path):
    fig, axes = plt.subplots(1, 2, figsize=(8.9, 3.5), layout="constrained")
    x = np.arange(3)
    for j, (rule, label) in enumerate(
        (("pooled", "Общий ранг"), ("balanced", "Групповой ранг"), ("unified", "Единый ранг с контекстом"))
    ):
        if rule == "unified":
            rows = [sites[s]["scaled_prefix"]["hourly"] for s in SITES]
        else:
            rows = [prior[s]["scaled_prefix"]["hourly"][rule] for s in SITES]
        n = [r.get("normal_days", r.get("days")) for r in rows]
        offset = x + 0.23 * (j - 1)
        axes[0].bar(offset, [r["false"][1] / d for r, d in zip(rows, n, strict=True)], width=0.22, label=label)
        axes[1].bar(offset, [r["available_targets"]["24"][1] / r["targets"][1] for r in rows], width=0.22)
    axes[0].axhline(0.025, ls="--", color="0.5")
    axes[0].set_ylabel("Ложных температурных тревог за сутки")
    axes[1].set_ylabel("Доля доступных температурных целей")
    axes[0].legend(fontsize=8)
    for ax in axes:
        ax.set_xticks(x, SITES)
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    check_small()
    previous = json.loads((E105_ROOT / "results/summary.json").read_text(encoding="utf-8"))["sites"]
    sites, arrays = {}, {}
    with np.load(E105_ROOT / "results/paths.npz", allow_pickle=False) as saved:
        for site in SITES:
            sample, table = site_records(site, args.smoke)
            sites[site] = {}
            arrays[f"{site}__episode"] = table.episode.to_numpy()
            arrays[f"{site}__start"] = table.start.to_numpy(dtype="datetime64[s]")
            for (mode, method, clock), rows in sample.items():
                key = f"{site}__{mode}__{method}__{clock}"
                baseline = np.concatenate([row["pooled"] for row in rows])
                np.testing.assert_array_equal(baseline, saved[f"{key}__pooled__release"][: len(table)])
                sites[site].setdefault(f"{mode}_{method}", {})[clock] = summarize(rows)
                arrays[f"{key}__release"] = np.concatenate([row["first"] for row in rows])
                arrays[f"{key}__end_rank"] = np.concatenate([row["rank"] for row in rows])
    if args.smoke:
        print("Passed direct ranks, monotonicity, role permutations, pooled parity and nine CARE episodes.")
        return
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    summary = {
        "versions": {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__},
        "sites": sites,
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    np.savez_compressed(out / "paths.npz", **arrays)
    chart(sites, previous, out / "comparison.png")


if __name__ == "__main__":
    main()

"""Compare recent mean loss and persistent high losses on the existing CARE archives."""

import argparse
import json
import platform
import runpy
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

from fleetcal import LossPathPolicy, PeriodCalibration

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
E103 = runpy.run_path(str(HERE.parent / "E103-care-profile-frontier" / "replay.py"))
E96, E95, E75, E13 = (E103[name] for name in ("E96", "E95", "E75", "E13"))
HOUR, DAY, ADDRESSES, SITES, MODES = (E103[name] for name in ("HOUR", "DAY", "ADDRESSES", "SITES", "MODES"))
CLOCKS = {**E103["CLOCKS"], "closing": np.array([24])}
METHODS = ("prefix", "rolling6", "persistent6", "persistent12")
DEADLINES = (12, 24)
PREFIX = E96["POLICY"]
CLOSING = LossPathPolicy(DAY, (DAY,), minimum_targets=18)
MINIMUM = E75["MINIMUM"]
MISSING = -np.inf


def reference_rows(split, fit_end, losses, flags):
    clean, other = flags
    starts = np.arange(split - DAY, max(fit_end, split - 270 * DAY) - 1, -DAY)[::-1]
    rows = starts[:, None] + np.arange(DAY)
    eligible = (
        (clean[rows].sum(axis=1) >= MINIMUM)
        & (~other[rows].any(axis=1))
        & (np.isfinite(losses[rows]).all(axis=2).sum(axis=1) >= MINIMUM)
    )
    used = rows[eligible]
    assert len(used) >= 39 and used[0, 0] >= fit_end and used[-1, -1] < split
    return used


def test_days(losses, split):
    observed = losses[split:]
    days = np.pad(observed, ((0, -len(observed) % DAY), (0, 0)), constant_values=np.nan)
    return days.reshape(-1, DAY, 2)


def existing_score(days, policy, clock):
    raw = np.empty(days.shape)
    for d, rows in enumerate(days):
        for j, values in enumerate(rows.T):
            raw[d, :, j] = [
                score if score is not None else MISSING for score in policy.scores(E75["loss_values"](values))
            ]
    return raw[:, clock - 1]


def recent(days, hours, support, rank):
    preceding = np.pad(days, ((0, 0), (hours - 1, 0), (0, 0)), constant_values=np.nan)
    windows = np.lib.stride_tricks.sliding_window_view(preceding, hours, axis=1)
    finite = np.isfinite(windows)
    counts = finite.sum(axis=-1)
    valid = (counts >= support) & (np.isfinite(days).cumsum(axis=1) >= 6)
    valid[:, : hours - 1] = False
    if rank is None:
        score = np.where(finite, windows, 0.0).sum(axis=-1) / np.maximum(counts, 1)
    else:
        ordered = np.partition(np.where(finite, windows, MISSING), hours - rank, axis=-1)
        score = ordered[..., -rank]
    return np.where(valid, score, MISSING)


def paths_for(days):
    return {
        "prefix": existing_score(days, PREFIX, CLOCKS["hourly"]),
        "rolling6": recent(days, 6, 4, None),
        "persistent6": recent(days, 6, 4, 3),
        "persistent12": recent(days, 12, 8, 6),
        "closing": existing_score(days, CLOSING, CLOCKS["closing"]),
    }


def calibration(paths):
    maxima = paths.max(axis=1)
    assert np.isfinite(maxima).all()
    cut = np.array([PeriodCalibration(v, horizon=DAY, level=0.025).threshold for v in maxima.T])
    pool = len(maxima)
    sorted_maxima = np.sort(maxima, axis=0)
    np.testing.assert_array_equal(cut, sorted_maxima[-((pool + 1) // 40)])
    finite_roles = np.array(
        [
            int(((pool - np.searchsorted(sorted_maxima[:, j], values, side="left")) <= pool // 40).sum())
            for j, values in enumerate(maxima.T)
        ]
    )
    assert np.all(finite_roles <= pool // 40)
    return cut, finite_roles


def alerts(paths, cut, clock):
    crossed = paths > cut
    return np.where(crossed.any(axis=1), clock[crossed.argmax(axis=1)], 0)


def check_mixed(bank, sample, cut, clock):
    healthy = bank[:1]
    original = alerts(healthy, cut, clock)[0]
    for j in range(len(ADDRESSES)):
        alt = healthy.copy()
        alt[:, :, 1 - j] = sample[:1, :, 1 - j]
        assert alerts(alt, cut, clock)[0, j] == original[j]


def event_offsets(starts, onset, calendar_hours):
    clock = np.arange(1, DAY + 1)
    offsets = np.asarray((starts - onset) / HOUR)[:, None] + clock[None, :]
    offsets[clock[None, :] > calendar_hours[:, None]] = np.nan
    return offsets


def audit_old(table, decisions, cut, suffix):
    for j, addr in enumerate(ADDRESSES):
        expected = table[f"{addr}_{suffix}"].fillna(0).to_numpy(dtype=int)
        np.testing.assert_array_equal(decisions[:, j], expected)
        label = "cutoff" if suffix == "alert" else "end_cutoff"
        np.testing.assert_allclose(cut[j], table[f"{addr}_{label}"].to_numpy(), rtol=1e-14)


def measure_variant(bank, late, clock, table, case, offsets, *, legacy=None):
    cut, held = calibration(bank)
    late = np.where(clock[None, :, None] <= table.calendar_hours.to_numpy()[:, None, None], late, MISSING)
    released = alerts(late, cut, clock)
    if legacy is not None:
        audit_old(table, released, cut, legacy)
    check_mixed(bank, late, cut, clock)
    normal = table.label.eq("normal") & table.calendar_hours.eq(DAY) & table.paired_hours.ge(MINIMUM)
    relevant = ((offsets > 0) & (offsets <= DAY)).any(axis=1)
    normalized = late / np.maximum(cut, 1e-12)
    event_paths = [None, None]
    events = []
    for j, address in enumerate(ADDRESSES):
        if case["targets"][j] is not True:
            continue
        delay = (table.start - pd.Timestamp(case["onset"])) / HOUR + released[:, j]
        timely = (released[:, j] > 0) & (delay > 0) & (delay <= DAY)
        first = float(delay[timely].min()) if timely.any() else None
        blocked = ((released[:, j] > 0) & (delay <= 0) & relevant).sum()
        if legacy is not None:
            name = "delay" if legacy == "alert" else "endpoint_delay"
            assert first == case[name][j]
        events.append(
            {
                "episode": case["episode"],
                "address": address,
                "asset": case["asset"],
                "delay": first,
                "early": int(blocked),
            }
        )
        event_paths[j] = (case["episode"], normalized[relevant, :, j], offsets[relevant][:, clock - 1])
    return {
        "decisions": released,
        "healthy": normalized[normal],
        "healthy_release": released[normal],
        "assets": table.asset.to_numpy()[normal],
        "events": events,
        "event_paths": event_paths,
        "cutoffs": cut,
        "finite_counts": held,
        "bank_size": len(bank),
    }


def replay_episode(source, meta, hourly, flags, channels, exogenous, saved):
    frame, split, onset, _ = hourly
    fit_end = source["FIT_HOURS"]
    episode = meta.event_id
    if not saved["raw"][0][episode]["available"]:
        assert not saved["scaled"][0][episode]["available"]
        return None
    residuals, fit_pairs = source["residuals"](frame, fit_end)
    raw = np.abs(residuals["context"][:, :2])
    context = E13["lagged_context"](frame, channels, exogenous)[:, [0, 2]]
    scaled, _ = E95["scaled_losses"](context, raw, fit_end)
    assert np.array_equal(np.isfinite(raw), np.isfinite(scaled))
    ref = reference_rows(split, fit_end, raw, flags)
    results = {}
    for mode, losses in zip(MODES, (raw, scaled), strict=True):
        cases, tables = saved[mode]
        case, table = cases[episode], tables[episode]
        assert (fit_pairs, len(ref)) == (case["fit_pairs"], case["bank"])
        assert table.start.tolist() == frame.index[split::DAY].tolist()
        late = test_days(losses, split)
        np.testing.assert_array_equal(np.isfinite(late).all(axis=2).sum(axis=1), table.paired_hours.to_numpy())
        history, paths = paths_for(losses[ref]), paths_for(late)
        offsets = event_offsets(pd.DatetimeIndex(table.start), onset, table.calendar_hours.to_numpy())
        for clock_name, clock in CLOCKS.items():
            for method in ("closing",) if clock_name == "closing" else METHODS:
                fixed = (
                    "end" if method == "closing" else "alert" if (clock_name, method) == ("hourly", "prefix") else None
                )
                index = np.zeros(1, dtype=int) if method == "closing" else clock - 1
                results[mode, clock_name, method] = measure_variant(
                    history[method][:, index], paths[method][:, index], clock, table, case, offsets, legacy=fixed
                )
    identity = saved["raw"][1][episode][["episode", "asset", "label", "start", "calendar_hours", "paired_hours"]]
    return results, identity


def replay_site(site, smoke):
    saved = {mode: E96["archive"](site, mode) for mode in MODES}
    variants = {}
    identity = []
    for i, args in enumerate(E95["site_inputs"](site)):
        output = replay_episode(*args, saved)
        if output is not None:
            results, cases = output
            identity.append(cases)
            for key, record in results.items():
                variants.setdefault(key, []).append(record)
        if smoke and i == 2:
            break
    return variants, pd.concat(identity, ignore_index=True)


def summary_for(records, clock):
    assets = np.concatenate([row["assets"] for row in records])
    count = np.concatenate([row["healthy_release"] for row in records]) > 0
    frame = pd.DataFrame(count, columns=ADDRESSES).assign(asset=assets)
    by_asset = frame.groupby("asset")
    counts = by_asset[list(ADDRESSES)].sum()
    sizes = by_asset.size()
    summary = {
        "days": len(frame),
        "assets": len(sizes),
        "false": count.sum(axis=0).tolist(),
        "interval": E75["clustered_interval"](counts.sum(axis=1), sizes),
        "finite_role_count": np.sum([row["finite_counts"] for row in records], axis=0).tolist(),
        "finite_role_periods": sum(row["bank_size"] for row in records),
        "finite_role_cap": sum(row["bank_size"] // 40 for row in records),
        "targets": [],
        "hits": {str(t): [] for t in DEADLINES},
        "episodes": {},
        "frontier": {},
    }
    all_events = [event for row in records for event in row["events"]]
    for j, addr in enumerate(ADDRESSES):
        events = [event for event in all_events if event["address"] == addr]
        summary["episodes"][addr] = events
        summary["targets"].append(len(events))
        for time in DEADLINES:
            summary["hits"][str(time)].append(
                sum(event["delay"] is not None and event["delay"] <= time for event in events)
            )
        if clock == "closing":
            continue
        paths = {
            "healthy": np.concatenate([row["healthy"][:, :, j] for row in records]),
            "events": [row["event_paths"][j] for row in records if row["event_paths"][j] is not None],
        }
        blocks = np.arange(paths["healthy"].shape[1])
        summary["frontier"][addr] = {
            str(time): E103["frontier"]([paths], blocks, time)["sites"][0] for time in DEADLINES
        }
        if clock == "hourly":
            summary["frontier"][addr]["individual"] = E103["individual_minima"](paths, 24)
    summary["mixed_false"] = summary["false"]
    return summary


def chart(sites, path):
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 4.0), layout="constrained")
    x = np.arange(len(SITES))
    labels = ("MAE с начала суток", "Среднее 6 ч", "Третья из 6 ч", "Шестая из 12 ч")
    for ax, addr in zip(axes, ADDRESSES, strict=True):
        for k, (name, label) in enumerate(zip(METHODS, labels, strict=True)):
            result = [sites[site]["scaled"]["hourly"][name]["frontier"][addr]["24"] for site in SITES]
            rates = [case["hits"] / case["target"] if case["target"] else np.nan for case in result]
            ax.bar(x + 0.18 * (k - 1.5), rates, width=0.17, label=label)
        ax.axhline(0.6, ls="--", color="0.5")
        ax.set_xticks(x, SITES)
        ax.set_title("Мощность" if addr == ADDRESSES[0] else "Температура масла")
    axes[0].set_ylabel("Предельная доля к 24 ч")
    axes[1].legend(loc="upper right", fontsize=8)
    fig.savefig(path, dpi=145)
    plt.close(fig)


def smoke_check():
    spans = np.ones((3, DAY, 2))
    spans[:, 5, :] = 50.0
    spans[1, 3:5] = 5.0
    spans[2, 2:5] = np.nan
    averages = recent(spans, 6, 4, None)
    persistence = recent(spans, 6, 4, 3)
    assert np.isneginf(persistence[:, :5]).all()
    assert averages[0, 5, 0] > 5.0 and persistence[0, 5, 0] == 1.0
    assert persistence[1, 5, 0] == 5.0 and persistence[1, 6, 0] == 5.0 and persistence[1, 11, 0] == 1.0
    assert np.isneginf(persistence[2, 5, 0])
    assert np.isneginf(recent(spans, 12, 8, 6)[:, :11]).all()
    test = np.full((2, 3, 2), 5.0)
    assert not alerts(test, 5.0, np.arange(1, 4)).any()
    tail = spans.copy()
    tail[:, 10:] += 500.0
    np.testing.assert_array_equal(recent(spans, 6, 4, 3)[:, :10], recent(tail, 6, 4, 3)[:, :10])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    smoke_check()
    sites, arrays = {}, {}
    for site in SITES:
        variants, rows = replay_site(site, args.smoke)
        if args.smoke:
            continue
        sites[site] = {mode: {clock: {} for clock in CLOCKS} for mode in MODES}
        arrays.update(
            {f"{site}__{key}": rows[key].to_numpy() for key in ("episode", "asset", "calendar_hours", "paired_hours")}
        )
        arrays[f"{site}__start"] = rows.start.to_numpy(dtype="datetime64[s]")
        arrays[f"{site}__normal"] = rows.label.eq("normal").to_numpy()
        for (mode, clock, method), records in variants.items():
            key = f"{site}__{mode}__{clock}__{method}"
            sites[site][mode][clock][method] = summary_for(records, clock)
            arrays[f"{key}__release"] = np.concatenate([row["decisions"] for row in records])
            arrays[f"{key}__cutoff"] = np.concatenate(
                [np.broadcast_to(row["cutoffs"], row["decisions"].shape) for row in records]
            )
    if args.smoke:
        print(
            "Passed causal windows, missing hours, strict releases, reference separation and E95 parity on nine episodes."
        )
        return
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    summary = {
        "versions": {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__},
        "sites": sites,
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    np.savez_compressed(out / "releases.npz", **arrays)
    chart(sites, out / "comparison.png")


if __name__ == "__main__":
    main()

"""Select a causal score profile on development cycles and rank whole test paths."""

import argparse
import json
import platform
import runpy
from itertools import product
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
E69_ROOT = HERE.parent / "E69-hydraulic-forecast-fleet"
E70_ROOT = HERE.parent / "E70-hydraulic-transfer-grid"
E70 = runpy.run_path(str(E70_ROOT / "replay.py"))
E69 = E70["E69"]
CLOCK = E70["CLOCK"]
POLICIES = E70["POLICIES"]
DEVELOPMENT_CLOCK = CLOCK[9:]
PROFILES = (
    "raw",
    "additive",
    "relative_1",
    "relative_0.75",
    "relative_1.25",
    "relative_0.5",
    "relative_1.5",
    "relative_2",
)
BOOT = (77801, 77802)


def cumulative(values, forecast):
    error = np.abs(values - forecast[:, None, None, None, :])
    return np.cumsum(error, axis=-1) / CLOCK


def development_scores(values):
    scores = np.empty_like(values)
    for held in range(values.shape[-2]):
        other = np.arange(values.shape[-2]) != held
        forecast = np.median(values[:, 0, 0, other], axis=1)
        scores[..., held : held + 1, :] = cumulative(values[..., held : held + 1, :], forecast)
    return scores


def transform(profile, scores, reference):
    if profile == "raw":
        return scores, np.zeros(len(CLOCK)), np.ones(len(CLOCK))
    if profile == "additive":
        center = np.median(reference, axis=0)
        return scores - center, center, np.ones(len(CLOCK))
    early = float(profile.removeprefix("relative_"))
    divisor = np.maximum(reference.max(axis=0), 1e-12) / np.where(CLOCK <= 30, early, 1.0)
    return scores / divisor, np.zeros(len(CLOCK)), divisor


def first(scores, cutoff, ticks):
    exceeds = scores > cutoff
    return np.where(exceeds.any(axis=-1), ticks[exceeds.argmax(axis=-1)], 0)


def targets(paths, delta):
    normal = paths[:, :, :1, :, -1]
    changed = paths[:, :, 1:, :, -1]
    return changed >= np.maximum(1.5 * normal, normal + delta[:, None, None, None])


def select(paths, eligible):
    # Development paths have dimensions repeat, physical regime, setting, second.
    bank = paths[0, 0]
    candidate_results = {}
    best = None
    for candidate in PROFILES:
        alarms = np.empty(paths.shape[:-1], dtype=int)
        for held in range(len(bank)):
            other = np.arange(len(bank)) != held
            reference = bank[other]
            reference_score, _, _ = transform(candidate, reference, reference)
            score, _, _ = transform(candidate, paths[..., held, :], reference)
            alarms[..., held] = first(score[..., 9:], reference_score[..., 9:].max(), DEVELOPMENT_CLOCK)
        false = (alarms[:, 0] > 0).sum(axis=1)
        timely = alarms[:, 1] > 0
        size = eligible.sum(axis=1)
        early = (eligible & timely & (alarms[:, 1] <= 30)).sum(axis=1)
        closed = (eligible & timely).sum(axis=1)
        early_rate = early / np.maximum(size, 1)
        closed_rate = closed / np.maximum(size, 1)
        rank = (
            bool((false <= 1).all()),
            bool((5 * closed >= 3 * np.maximum(size, 1)).all()),
            float(early_rate.min()),
            float(early_rate.mean()),
            float(closed_rate.min()),
            -int(false.sum()),
        )
        candidate_results[candidate] = {
            "false": false.tolist(),
            "targets": size.tolist(),
            "early": early.tolist(),
            "closed": closed.tolist(),
        }
        if best is None or rank > best[0]:
            best = (rank, candidate)
    return best[1], candidate_results


def descriptive_intervals(last):
    counts = (last > 0).T.astype(int)
    intervals = []
    for seed in BOOT:
        take = np.random.default_rng(seed).integers(0, len(counts), size=(4000, len(counts)))
        sampled = counts[take].mean(axis=1)
        intervals.append(
            np.quantile(np.column_stack((sampled, sampled.sum(axis=1))), (0.025, 0.975), axis=0).T.tolist()
        )
    return intervals


def outcomes(releases, eligible, horizons, full):
    normal = releases[:, :, 0] > 0
    changed = releases[:, :, 1:]
    result = {
        "false": normal.sum(axis=-1).tolist(),
        "targets": eligible.sum(axis=-1).tolist(),
        "hits": {str(t): (eligible & (changed > 0) & (changed <= t)).sum(axis=-1).tolist() for t in horizons},
        "mixed": {},
    }
    for level in range(changed.shape[2]):
        for altered in ((True, False), (False, True)):
            altered = np.asarray(altered)
            combined = np.where(altered[:, None, None], changed[:, :, level], releases[:, :, 0])
            key = f"{level + 1}_{np.flatnonzero(altered)[0]}"
            result["mixed"][key] = (combined[~altered] > 0).sum(axis=(0, 2)).tolist()
    if full:
        assert np.all(normal[:, 0].sum(axis=-1) <= 1)
        result["last_intervals"] = descriptive_intervals(releases[:, 1, 0])
    return result


def threshold_diagnostics(policies, fitted, cutoffs, sensors, ticks, pool, test):
    diagnostic = {}
    for j, sensor in enumerate(sensors):
        center = np.asarray(fitted[sensor]["center"])[ticks - 1]
        scale = np.asarray(fitted[sensor]["divisor"])[ticks - 1]
        diagnostic[sensor] = {
            "raw_cutoff_median": float(np.median(cutoffs["raw"][j])),
            "selected_cutoff_in_mae_units": np.median(
                center + cutoffs["selected"][j, :, None] * scale, axis=0
            ).tolist(),
            "seconds": ticks.tolist(),
            "maximizing_seconds": {
                name: [
                    int(ticks[np.argmax(policies[name][j, 0, 0, pool[pool != i]][:, ticks - 1]) % len(ticks)])
                    for i in test
                ]
                for name in ("raw", "selected")
            },
        }
    return diagnostic


def group_result(group, loader, saved, smoke):
    settings, rows, values = loader["load"]()
    sensors = loader["SENSORS"][:2]
    values = values[:2]
    delta = np.ones(2) if group == "cooling" else E70["DELTA"][:2]
    summaries = []
    artifacts = {"settings": settings, "source_rows": rows}
    for seed in loader["SEEDS"][:1] if smoke else loader["SEEDS"]:
        roles = np.random.default_rng(seed).permutation(len(settings))
        dev, pool = roles[:8], roles[8:]
        test = pool[:3] if smoke else pool
        assert not np.intersect1d(dev, pool).size
        forecast = np.median(values[:, 0, 0, dev], axis=1)
        raw = cumulative(values, forecast)
        developed = development_scores(values[..., dev, :])
        assert np.isfinite(developed).all()
        development_targets = targets(developed, delta)
        selected = [select(path, match[:, 0]) for path, match in zip(developed, development_targets, strict=True)]
        policies = {"raw": raw, "additive": np.empty_like(raw), "selected": np.empty_like(raw)}
        fitted = {"additive": {}, "selected": {}}
        for name in ("additive", "selected"):
            for j, sensor in enumerate(sensors):
                profile = "additive" if name == "additive" else selected[j][0]
                score, center, divisor = transform(profile, raw[j], developed[j, 0, 0])
                policies[name][j] = score
                fitted[name][sensor] = {"profile": profile, "center": center.tolist(), "divisor": divisor.tolist()}
        eligible = targets(raw[..., test, :], delta)
        sample = {
            "seed": seed,
            "models": sensors,
            "levels": list(loader["LEVELS"]),
            "development": {sensor: selected[j][1] for j, sensor in enumerate(sensors)},
            "fitted": fitted,
            "policies": {},
        }
        artifacts.update(
            {f"dev_{seed}": dev, f"test_{seed}": test, f"target_{seed}": eligible, f"forecast_{seed}": forecast}
        )
        for horizon, stride in POLICIES:
            label = f"{horizon}_{stride}"
            ticks = np.arange(10, horizon + 1, stride)
            records, cutoffs = {}, {}
            for name, paths in (*policies.items(), ("closing", raw)):
                review = ticks[-1:] if name == "closing" else ticks
                cut, released = E70["local_alerts"](paths[..., review - 1], review, pool, test, 2)
                if group == "leak" and name in ("raw", "closing"):
                    old = "alerts" if name == "raw" else "endpoint"
                    old_key = f"{old}_{seed}_{label}"
                    np.testing.assert_array_equal(released, saved[old_key][..., : len(test)])
                if group == "cooling" and label == "60_1" and name in ("raw", "closing"):
                    key = "alarms" if name == "raw" else "end_alarms"
                    np.testing.assert_array_equal(released, saved[f"{key}_{seed}"][..., : len(test)])
                records[name] = outcomes(released, eligible, (30, 60) if horizon == 60 else (30,), not smoke)
                cutoffs[name] = cut
                artifacts[f"{name}_releases_{seed}_{label}"] = released
                artifacts[f"{name}_cutoff_{seed}_{label}"] = cut
            sample["policies"][label] = records
            if label == "60_1":
                sample["threshold_diagnostics"] = threshold_diagnostics(
                    policies, fitted["selected"], cutoffs, sensors, ticks, pool, test
                )
        summaries.append(sample)
    return summaries, artifacts


def assessment(groups):
    result = {}
    for records in groups.values():
        for sensor in records[0]["models"]:
            cells = []
            for record in records:
                j = record["models"].index(sensor)
                baseline = record["policies"]["60_1"]["raw"]
                candidate = record["policies"]["60_1"]["selected"]
                for repeat in range(2):
                    n = candidate["targets"][j][repeat][0]
                    early = candidate["hits"]["30"][j][repeat][0]
                    closing = candidate["hits"]["60"][j][repeat][0]
                    false = candidate["false"][j][repeat]
                    cells.append(
                        {
                            "seed": record["seed"],
                            "repeat": ("first", "last")[repeat],
                            "passes": n >= 20 and 5 * min(early, closing) >= 3 * n and false <= 1,
                            "improves": early > baseline["hits"]["30"][j][repeat][0]
                            and false <= baseline["false"][j][repeat],
                        }
                    )
            result[sensor] = cells
    return {
        "by_address": result,
        "paired_leak_passes": all(c["passes"] for name in ("PS1", "FS1") for c in result[name]),
        "cooling_preserved": all(c["passes"] for name in ("TS1", "TS2") for c in result[name]),
        "fs1_mechanism_passes": all(c["passes"] and c["improves"] for c in result["FS1"]),
        "three_equal_addresses_ready": 0.05 / 3 >= 1 / 40,
    }


def plot(groups, path):
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.8), layout="constrained", sharey=True)
    for ax, (group, data) in zip(axes, groups.items(), strict=True):
        cells = list(product(range(2), range(2), range(2)))
        for i, (split, sensor, repeat) in enumerate(cells):
            item = data[split]
            row = item["policies"]["60_1"]
            n = row["raw"]["targets"][sensor][repeat][0]
            if n:
                for offset, method, color, label in (
                    (-0.15, "raw", "C0", "Исходный MAE"),
                    (0.15, "selected", "C1", "Выбранный профиль"),
                ):
                    hits = row[method]["hits"]["30"][sensor][repeat][0]
                    ax.bar(i + offset, hits / n, width=0.28, color=color, label=label if i == 0 else None)
        ax.axhline(0.6, ls="--", color="0.4")
        ax.set_xticks(
            range(len(cells)),
            [f"{data[s]['models'][j]}\n{s + 1}.{r + 1}" for s, j, r in cells],
            fontsize=8,
        )
        ax.set_title("Охлаждение" if group == "cooling" else "Утечка")
    axes[0].set_ylabel("Доля целей с тревогой к 30 с")
    axes[1].legend()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def smoke_check():
    paths = np.tile(CLOCK, (3, 1)).astype(float)
    reference, sample = paths[:2], paths[-1]
    transformed, center, scale = transform("relative_2", sample, reference)
    np.testing.assert_array_equal(transformed, np.where(CLOCK <= 30, 2, 1))
    assert not center.any() and scale[29] == 15 and scale[30] == 31
    assert first(np.array([2.0, 2.1, 9.0]), 2.0, np.array([10, 12, 14])) == 12
    phase = np.ones((2, 60))
    original = np.full((2, 2, 3, 8, 60), 2.0)
    perturbed = original.copy()
    perturbed[..., 30:] += 15.0
    np.testing.assert_array_equal(cumulative(original, phase)[..., :30], cumulative(perturbed, phase)[..., :30])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    smoke_check()
    groups, arrays = {}, {}
    for group, root, loader in (("cooling", E69_ROOT, E69), ("leak", E70_ROOT, E70)):
        with np.load(root / "results/paths.npz", allow_pickle=False) as saved:
            groups[group], artifact = group_result(group, loader, saved, args.smoke)
        arrays.update({f"{group}_{key}": value for key, value in artifact.items()})
    if args.smoke:
        print("Passed separate role selection, causal prefixes, strict first release and E69/E70 raw parity.")
        return
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    record = {
        "versions": {"python": platform.python_version(), "numpy": np.__version__},
        "groups": groups,
        "assessment": assessment(groups),
    }
    (out / "summary.json").write_text(json.dumps(record, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    np.savez_compressed(out / "paths.npz", **arrays)
    plot(groups, out / "comparison.png")


if __name__ == "__main__":
    main()
